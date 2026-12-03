{
    "name": "Payment Provider: Sela Pay",
    "version": "19.0.1.0.0",
    "category": "Accounting/Payment Providers",
    "sequence": 350,
    "summary": "Accept Libyan payment methods in LYD through the Sela Pay hosted payment page.",
    "description": " ",  # Non-empty string to avoid loading the README file.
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
