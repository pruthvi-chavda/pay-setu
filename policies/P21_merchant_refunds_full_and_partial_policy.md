---
id: P21
title: Merchant Refunds (Full and Partial) Policy
category: Refunds
last_updated: 2026-05-11
---

# P21: Merchant Refunds (Full and Partial) Policy

Full KYC merchants can initiate full or partial refunds directly from the PaySetu Merchant Dashboard or `/v1/refunds` API.

- **Refund Window:** Refunds can be triggered up to **90 calendar days** from the original transaction timestamp.
- **Funding Source:** Refund amounts are deducted first from the merchant's current **unsettled balance**. If the unsettled balance is insufficient, the merchant must load funds into their PaySetu Refund Pool via NEFT/UPI before initiating the refund.
- **Customer Credit Timeline:** Instant UPI refunds reflect in the customer's bank account within **2 to 10 minutes** (maximum T+1 working day if the beneficiary bank experiences downtime).
- **MDR Treatment on Refunds:** Original MDR and GST charged on RuPay Credit Card on UPI or PPI Wallet transactions are **non-refundable** even when the merchant refunds the customer in full.
