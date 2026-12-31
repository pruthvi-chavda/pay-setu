---
id: P24
title: Developer API, Webhooks, and Idempotency Specification
category: Developer API
last_updated: 2026-09-10
---

# P24: Developer API, Webhooks, and Idempotency Specification

Merchants integrating PaySetu Checkout via REST API must follow strict webhook security and idempotency standards:

- **Webhook Signature Verification:** Every webhook payload includes the `X-PaySetu-Signature` header containing an **HMAC-SHA256** hex digest computed over the raw request body using the merchant's Webhook Secret. Never trust client-side browser redirect status alone; always verify webhooks server-side.
- **Webhook Timeout & Retries:** Your endpoint must return HTTP `200` within **10 seconds**. Failed deliveries are retried up to **5 times** using exponential backoff over a **24-hour window** before the event is marked dead-letter.
- **Idempotency:** Pass a unique UUID in the `Idempotency-Key` header on `POST /v1/orders` and `POST /v1/refunds` requests to prevent duplicate charges during network retries; keys remain cached for **24 hours**.
