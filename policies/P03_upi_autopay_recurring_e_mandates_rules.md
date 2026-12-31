---
id: P03
title: UPI AutoPay (Recurring e-Mandates) Rules
category: Recurring Payments
last_updated: 2026-06-18
---

# P03: UPI AutoPay (Recurring e-Mandates) Rules

PaySetu supports UPI AutoPay for recurring subscriptions, utility bills, SIPs, and merchant SaaS billing.

- **No-PIN Execution Cap (General):** Recurring debits up to **₹15,000 per transaction** execute automatically without Additional Factor of Authentication (AFA / UPI PIN) after initial mandate creation.
- **Enhanced No-PIN Cap:** For Mutual Fund SIPs, Insurance premiums, and Credit Card bill repayments, auto-debits execute without UPI PIN up to **₹1,00,000 per transaction**.
- **Pre-Debit Notification:** PaySetu dispatches a mandatory pre-debit alert at least **24 hours** before every scheduled execution.
- **Pause & Revoke:** Customers can pause, modify the upper cap, or permanently revoke an active mandate at any time inside the PaySetu app before the debit window opens.
