from odoo import api, fields, models, release
from odoo.tools import urls

from odoo.addons.payment_sela import const
from odoo.addons.payment_sela.controllers.main import SelaController


class PaymentProvider(models.Model):
    _inherit = "payment.provider"

    code = fields.Selection(selection_add=[("sela", "Sela Pay")], ondelete={"sela": "set default"})
    sela_access_token = fields.Char(
        string="Sela Pay Live Access Token",
        help="The access token starting with sl_live_, from Sela Pay > Settings > Integration"
        " tools.",
        copy=False,
        groups="base.group_system",
    )
    sela_test_access_token = fields.Char(
        string="Sela Pay Test Access Token",
        help="The access token starting with sl_test_. It is used while the provider is in test mode:"
        " no real money moves.",
        copy=False,
        groups="base.group_system",
    )
    sela_webhook_url = fields.Char(
        string="Sela Pay Notification URL",
        help="Add this address in Sela Pay > Settings > Integration tools > Notification"
        " addresses, so that orders are confirmed even when the customer closes the browser.",
        compute="_compute_sela_webhook_url",
    )

    # === COMPUTE METHODS === #

    @api.depends("code")
    def _compute_sela_webhook_url(self):
        for provider in self:
            if provider.code == "sela":
                provider.sela_webhook_url = urls.urljoin(
                    provider.get_base_url(), SelaController._webhook_url
                )
            else:
                provider.sela_webhook_url = False

    def _get_supported_currencies(self):
        """Override of `payment` to return the supported currencies."""
        supported_currencies = super()._get_supported_currencies()
        if self.code == "sela":
            supported_currencies = supported_currencies.filtered(
                lambda c: c.name in const.SUPPORTED_CURRENCIES
            )
        return supported_currencies

    # === CRUD METHODS === #

    def _get_default_payment_method_codes(self):
        """Override of `payment` to return the default payment method codes."""
        self.ensure_one()
        if self.code != "sela":
            return super()._get_default_payment_method_codes()
        return const.DEFAULT_PAYMENT_METHOD_CODES

    # === BUSINESS METHODS === #

    def _sela_get_access_token(self):
        """Return the access token matching the mode of the provider.

        :return: The live token when the provider is enabled, the test token in test mode.
        :rtype: str
        """
        self.ensure_one()
        token = (
            self.sela_access_token if self.state == "enabled" else self.sela_test_access_token
        )
        return (token or "").strip()

    # === REQUEST HELPERS === #

    def _build_request_url(self, endpoint, **kwargs):
        """Override of `payment` to build the request URL."""
        if self.code != "sela":
            return super()._build_request_url(endpoint, **kwargs)

        base_url = (
            self.env["ir.config_parameter"].sudo().get_param(const.API_URL_PARAM) or const.API_URL
        )
        return urls.urljoin(base_url.rstrip("/") + "/", endpoint.strip("/"))

    def _build_request_headers(self, *args, **kwargs):
        """Override of `payment` to build the request headers."""
        if self.code != "sela":
            return super()._build_request_headers(*args, **kwargs)

        module_version = self.env.ref("base.module_payment_sela").installed_version
        return {
            "Accept": "application/json",
            "Authorization": f"Bearer {self._sela_get_access_token()}",
            "Content-Type": "application/json",
            "User-Agent": f"Odoo/{release.version} SelaPayOdoo/{module_version}",
        }

    def _parse_response_error(self, response):
        """Override of `payment` to parse the error message."""
        if self.code != "sela":
            return super()._parse_response_error(response)

        error = response.json().get("error") or {}
        message = error.get("message") or response.text
        code = error.get("code")
        return f"{message} ({code})" if code else message
