# Sela Pay payment provider for Odoo

Accept Libyan payment methods in Libyan dinars (LYD) on your Odoo eCommerce, invoices and payment links. The customer is sent to the Sela Pay hosted payment page, picks a bank or wallet, pays, and comes back to Odoo with the order confirmed.

Documentation: https://pay.selapay.ly/docs/plugins/odoo

## Requirements

- A Sela Pay merchant account: https://pay.selapay.ly
- An Odoo database whose sales currency is LYD (activate it under Accounting > Configuration > Currencies).
- Odoo.sh or a self-hosted Odoo. Odoo Online does not accept third-party Python modules.

## Setup

1. Install the module, then open Accounting (or Website) > Configuration > Payment Providers > Sela Pay.
2. Paste the test access token (`sl_test_…`) from the Sela Pay dashboard (Settings > Integration tools), and the live token (`sl_live_…`) when you are ready.
3. Copy the Notification URL shown on the form into the Sela Pay dashboard (Integration tools > Notification addresses), with the payment events selected.
4. Set the state to "Test Mode" to try it, then to "Enabled" to take real payments.

## How an order is confirmed

Odoo never trusts what the browser or a notification says. Whenever the customer comes back, or Sela Pay sends a notification, Odoo reads the payment back from the Sela Pay API with your access token and applies the status it gets: paid, open, failed, expired or cancelled.

## Data sent to Sela Pay

The amount, the currency, the transaction reference, and the customer's name, email and phone when they are filled in. Nothing else leaves your database. Sela Pay privacy policy: https://selapay.ly/legal/privacy

## License

LGPL-3
