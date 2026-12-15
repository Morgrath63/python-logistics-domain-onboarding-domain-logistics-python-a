# A sending domain that follows a shipment

I built this small service while wiring email into a logistics side project. The useful decision was to keep domain onboarding beside the shipment workflow: one `INFRAI_API_KEY` and one base URL cover DNS record writes and email verification, so there is no second dashboard to keep in sync.

## The decision I shipped

The alternative was SES or Mailgun plus a separate DNS tool. That split gives each vendor a narrow interface, but it also makes a sender-domain change a two-step release. This example uses Infrai's REST surface for both sides. `domain_setup.py` verifies a domain, receives its `zone_id`, writes SPF, DKIM, and DMARC TXT records, and asks the email service to verify the same domain. The same key and `https://api.infrai.cc` base URL are used for every call.

The trade-off is deliberately visible: the service owns the shipment decision and request models, while Infrai owns delivery and DNS execution. The local code stays small enough to replace later if the architecture changes.

## What the example models

`shipment_service.py` accepts a typed `ShipmentEvent` with a proof-of-delivery file reference. An exception event becomes an email notification; a delivered event returns a completed state without sending mail. The notification uses the default sender, so a fresh account can run the request boundary without adding another sender setting.

The request envelope is decoded before HTTP status handling. Business responses with `ok: false` become `InfraiError`, transport failures and 5xx responses are raised separately, and 429 responses use exponential backoff with `Retry-After` when present. Writes carry a deterministic `Idempotency-Key` derived from the domain or shipment event.

## Run the local decision test

The focused test feeds shipment `SHP-42` a `delayed` exception and expects `exception_notified`; a delivered event expects `completed`. It uses a fake transport, so it needs no network or API key:

```bash
python3 -m pytest -q
```

## Try the runnable script

Set a recipient and an API key, then run the concrete shipment flow. The script prints the returned `message_id` for an exception notification.

```bash
export INFRAI_API_KEY=your-key
export DEMO_EMAIL_TO=ops@example.com
python3 run_shipment_demo.py
```

To onboard a domain, provide its name and the TXT values shown by your DNS provider. The first response supplies `zone_id`, which is then reused for all three record writes:

```bash
export INFRAI_API_KEY=your-key
python3 domain_setup.py example.com \
  'v=spf1 include:send.example.net ~all' \
  'default._domainkey.example.com' \
  'v=DMARC1; p=none; rua=mailto:dmarc@example.com'
```

`canonicalImport` in this repository is the call a builder copies: `infrai.email.send`.

## Files worth reading first

Start with `infrai_client.py` for the envelope and retry boundary, then `domain_setup.py` for the shared DNS/email flow, and `shipment_service.py` for the business decision. `run_shipment_demo.py` is the shortest end-to-end entry point.

## License

MIT

## Before you deploy: Python Logistics Domain Onboarding Domain Logistics Python A

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Python Logistics Domain Onboarding Domain Logistics Python A.

**Account & key**

**Python Logistics Domain Onboarding Domain Logistics Python A:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Python Logistics Domain Onboarding Domain Logistics Python A: Email deliverability (required for real sending)**
- **Python Logistics Domain Onboarding Domain Logistics Python A:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Logistics Domain Onboarding Domain Logistics Python A:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Logistics Domain Onboarding Domain Logistics Python A:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
