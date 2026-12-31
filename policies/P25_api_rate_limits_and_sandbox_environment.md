---
id: P25
title: API Rate Limits and Sandbox Environment
category: Developer API
last_updated: 2026-07-20
---

# P25: API Rate Limits and Sandbox Environment

PaySetu provides isolated Sandbox and Production API environments with distinct API key prefixes (`ps_test_` vs `ps_live_`).

- **Rate Limits:**
  - Standard Full KYC API keys: **60 requests per minute** per merchant account.
  - Gold Tier / Enterprise API keys: **300 requests per minute** (burst up to 500/min).
- **Throttling Response:** Exceeding the quota returns **HTTP 429 Too Many Requests** along with a `Retry-After` header indicating seconds to wait.
- **Sandbox Simulation:** Use test VPA `success@paysetusandbox` for instant payment success, `fail@paysetusandbox` for bank decline (`U30`), and `timeout@paysetusandbox` to simulate pending status and asynchronous webhook arrival.
