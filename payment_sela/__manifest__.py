{
    "name": "Sela Pay Payment Provider",
    "version": "19.0.1.0.0",
    "category": "Accounting/Payment Providers",
    "sequence": 350,
    "summary": "Accept Libyan payment methods in LYD through the Sela Pay hosted payment page.",
    "description": """
Sela Pay payment provider
=========================
Redirects the customer to the Sela Pay hosted payment page and confirms the order after reading
the payment back from the Sela Pay API.

External service: this module needs a Sela Pay merchant account and calls the Sela Pay API
(pay.selapay.ly). Data sent when a customer chooses to pay with Sela Pay: the amount, the currency,
the transaction reference, and the customer's name, email and phone when they are filled in.
""",
    "author": "Sela Pay",
    "website": "https://selapay.ly",
    "support": "admin@selapay.ly",
    "depends": ["payment"],
    "data": [
        "views/payment_sela_templates.xml",
        "views/payment_provider_views.xml",
        "data/payment_method_data.xml",
        "data/payment_provider_data.xml",
    ],
    "images": ["static/description/banner.png", "static/description/checkout_screenshot.png"],
    "post_init_hook": "post_init_hook",
    "uninstall_hook": "uninstall_hook",
    "license": "LGPL-3",
    "installable": True,
}
