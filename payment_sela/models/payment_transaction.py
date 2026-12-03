import re
from urllib.parse import quote

from odoo import api, models
from odoo.exceptions import ValidationError
from odoo.tools import urls

from odoo.addons.payment.logging import get_payment_logger
from odoo.addons.payment_sela import const
from odoo.addons.payment_sela.controllers.main import SelaController

_logger = get_payment_logger(__name__)


class PaymentTransaction(models.Model):
    _inherit = "payment.transaction"

    def _get_specific_rendering_values(self, processing_values):
        """Override of `payment` to return Sela Pay-specific rendering values.

        Note: self.ensure_one() from `_get_processing_values`

        :param dict processing_values: The generic and specific processing values of the transaction
        :return: The dict of provider-specific rendering values
        :rtype: dict
        """
        if self.provider_code != "sela":
            return super()._get_specific_rendering_values(processing_values)

        if round(self.amount, const.AMOUNT_DECIMALS) != round(self.amount, 6):
            self._set_error(
                self.env._("Sela Pay accepts amounts with at most two decimals. Round the total.")
            )
            return {}

        payload = self._sela_prepare_payment_request_payload()
        try:
            try:
                response = self._send_api_request("POST", "payments", json=payload)
            except ValidationError as error:
                # A reference can only be used once per Sela Pay account. Another database of the
                # same merchant may have used it: retry without it (it stays in the metadata).
                if "INVALID_INVOICE_NUMBER" not in str(error):
                    raise
                payload.pop("reference", None)
                response = self._send_api_request("POST", "payments", json=payload)
        except ValidationError as error:
            self._set_error(str(error))
            return {}

        payment = response.get("data") or {}
        if not payment.get("id") or not payment.get("url"):
            self._set_error(self.env._("Sela Pay did not return a payment page."))
            return {}

        # The provider reference is set now to allow reading the payment back after redirection.
        self.provider_reference = payment["id"]
        return {"api_url": payment["url"], "http_method": "get", "url_params": {}}

    def _sela_prepare_payment_request_payload(self):
        """Create the payload of the payment request based on the transaction values.

        :return: The request payload.
        :rtype: dict
        """
        base_url = self.provider_id.get_base_url()
        return_url = urls.urljoin(base_url, SelaController._return_url)
        return_url = f"{return_url}?ref={quote(self.reference, safe='')}"
        lang = self.partner_lang or self.env.context.get("lang") or ""

        customer = {}
        if self.partner_name:
            customer["name"] = self.partner_name[:255]
        if self.partner_email and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", self.partner_email):
            customer["email"] = self.partner_email
        phone = re.sub(r"[^0-9+]", "", self.partner_phone or "")
        if 6 <= len(phone) <= 20:
            customer["phone"] = phone

        payload = {
            "amount": f"{self.amount:.{const.AMOUNT_DECIMALS}f}",
            "currency": self.currency_id.name,
            "reference": self.reference[:100],
            "description": self.reference[:255],
            "return_url": return_url,
            "cancel_url": return_url,
            "metadata": {"odoo_reference": self.reference, "source": "odoo"},
            "locale": "ar" if lang.startswith("ar") else "en",
        }
        if customer:
            payload["customer"] = customer
        return payload

    @api.model
    def _extract_reference(self, provider_code, payment_data):
        """Override of `payment` to extract the reference from the payment data."""
        if provider_code != "sela":
            return super()._extract_reference(provider_code, payment_data)
        return payment_data.get("ref")

    def _extract_amount_data(self, payment_data):
        """Override of `payment` to extract the amount and currency from the payment data."""
        if self.provider_code != "sela":
            return super()._extract_amount_data(payment_data)

        return {
            "amount": float(payment_data.get("amount") or 0),
            "currency_code": payment_data.get("currency"),
        }

    def _apply_updates(self, payment_data):
        """Override of `payment` to update the transaction based on the payment data."""
        if self.provider_code != "sela":
            super()._apply_updates(payment_data)
            return

        # Never apply the data of another payment to this transaction.
        payment_id = payment_data.get("id")
        if not payment_id or (self.provider_reference and payment_id != self.provider_reference):
            self._set_error(self.env._("Received data that do not match this transaction."))
            return
        self.provider_reference = payment_id

        status = payment_data.get("status")
        if status in const.STATUS_MAPPING["pending"]:
            self._set_pending()
        elif status in const.STATUS_MAPPING["done"]:
            self._set_done()
        elif status in const.STATUS_MAPPING["cancel"]:
            self._set_canceled(self.env._("The payment was not completed (%s).", status))
        elif status in const.STATUS_MAPPING["error"]:
            self._set_error(self.env._("The payment failed at Sela Pay."))
        else:
            _logger.info(
                "Received data with invalid payment status (%s) for transaction %s.",
                status,
                self.reference,
            )
            self._set_error(self.env._("Received data with invalid payment status: %s.", status))
