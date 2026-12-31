---
id: P31
title: SIM Binding and Single-Device Session Policy
category: Security & Access
last_updated: 2026-04-30
---

# P31: SIM Binding and Single-Device Session Policy

PaySetu enforces hardware-level SIM binding on all consumer and merchant logins:

- **Single Active Device:** A mobile number can remain logged into PaySetu UPI on **only 1 mobile device at a time**. Signing in on a second device immediately revokes the session on the previous phone.
- **Outbound SMS Verification:** Activation requires sending an encrypted verification SMS directly from the bank-registered SIM inserted inside the device (standard carrier SMS charges may apply; active outgoing SMS pack is required).
- **Dual-SIM Phones:** Removing the registered SIM, swapping it to another slot, or toggling SIM hardware IDs triggers mandatory re-verification before the next UPI payment.
