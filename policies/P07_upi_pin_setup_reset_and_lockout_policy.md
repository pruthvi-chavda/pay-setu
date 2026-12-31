---
id: P07
title: UPI PIN Setup, Reset, and Lockout Policy
category: Security & Access
last_updated: 2026-04-12
---

# P07: UPI PIN Setup, Reset, and Lockout Policy

Customers can set or reset their 4-digit or 6-digit UPI PIN (length is dictated by the issuing bank) directly inside PaySetu using either:

1. **Debit Card Verification:** Last 6 digits of the active debit card + expiry date + bank SMS OTP.
2. **Aadhaar OTP Verification:** Available for NPCI-enabled banks where the mobile number registered with UIDAI matches the bank-registered mobile number.

- **Wrong PIN Lockout:** Entering an incorrect UPI PIN **3 consecutive times** locks UPI transactions on that bank account for **24 hours**.
- **Early Unlock:** PaySetu Support cannot manually lift a 24-hour bank PIN lockout; the user must either wait 24 hours or complete a fresh UPI PIN reset using their Debit Card or Aadhaar OTP.
