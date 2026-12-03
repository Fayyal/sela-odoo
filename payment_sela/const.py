# The Sela Pay API (https://pay.selapay.ly/docs). The access token selects live or test mode.
API_URL = "https://pay.selapay.ly/api/v2/"

# System parameter that overrides the API URL (staging or self-tests only).
API_URL_PARAM = "payment_sela.api_url"

# Sela Pay settles in Libyan dinars only.
SUPPORTED_CURRENCIES = ("LYD",)

# The codes of the default payment methods to activate.
DEFAULT_PAYMENT_METHOD_CODES = {"sela"}

# Sela Pay amounts carry at most two decimals.
AMOUNT_DECIMALS = 2

# Mapping of Sela Pay payment statuses to Odoo transaction states.
STATUS_MAPPING = {
    "pending": ("open",),
    "done": ("paid",),
    "cancel": ("cancelled", "expired"),
    "error": ("failed",),
}
