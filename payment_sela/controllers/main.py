import pprint

from werkzeug.exceptions import ServiceUnavailable

from odoo import http
from odoo.exceptions import ValidationError
from odoo.http import request

from odoo.addons.payment.logging import get_payment_logger

_logger = get_payment_logger(__name__)


class SelaController(http.Controller):
    _return_url = "/payment/sela/return"
    _webhook_url = "/payment/sela/webhook"

    @http.route(
        _return_url,
        type="http",
        auth="public",
        methods=["GET", "POST"],
        csrf=False,
        save_session=False,
    )
    def sela_return_from_checkout(self, **data):
        """Process the return of the customer from the Sela Pay payment page.

        The query string is never trusted: it only tells which transaction to refresh. The payment
        is then read back from the Sela Pay API with the access token of the provider.

        :param dict data: The transaction reference (`ref`) embedded in the return URL, along with
                          the parameters appended by Sela Pay.
        """
        _logger.info("Handling redirection from Sela Pay with data:\n%s", pprint.pformat(data))
        try:
            tx_sudo = request.env["payment.transaction"].sudo()._search_by_reference("sela", data)
            self._verify_and_process(tx_sudo)
        except ValidationError:
            _logger.error("Unable to read the payment back from Sela Pay.")
        return request.redirect("/payment/status")

    @http.route(_webhook_url, type="http", auth="public", methods=["POST"], csrf=False)
    def sela_webhook(self, **_kwargs):
        """Process the notification sent by Sela Pay when the status of a payment changes.

        The body is only used to find the transaction. The payment is then read back from the Sela
        Pay API, so a forged notification cannot change the state of an order.

        :return: An empty string to acknowledge the notification.
        :rtype: str
        :raise ServiceUnavailable: If the payment could not be read back, so that Sela Pay retries.
        """
        try:
            data = request.get_json_data()
        except ValueError:
            data = {}
        if not isinstance(data, dict):
            data = {}
        _logger.info("Notification received from Sela Pay with data:\n%s", pprint.pformat(data))

        payment_id = data.get("trx_id") or data.get("trx_ref")
        if not payment_id:
            return ""  # Not a payment event (e.g. a payout event): nothing to do.

        tx_sudo = (
            request.env["payment.transaction"]
            .sudo()
            .search(
                [("provider_reference", "=", str(payment_id)), ("provider_code", "=", "sela")],
                limit=1,
            )
        )
        try:
            self._verify_and_process(tx_sudo)
        except ValidationError as error:
            _logger.error("Unable to read the payment back from Sela Pay.")
            raise ServiceUnavailable from error
        return ""  # Acknowledge the notification.

    @staticmethod
    def _verify_and_process(tx_sudo):
        """Read the payment back from Sela Pay and process it on the transaction.

        :param payment.transaction tx_sudo: The transaction to refresh, possibly empty.
        :return: None
        :raise ValidationError: If the payment could not be read back from Sela Pay.
        """
        if not tx_sudo or not tx_sudo.provider_reference:
            return

        response = tx_sudo._send_api_request("GET", f"payments/{tx_sudo.provider_reference}")
        tx_sudo._process("sela", response.get("data") or {})
