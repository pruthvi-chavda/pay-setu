---
id: P12
title: Static vs Dynamic Merchant QR Codes and VPA Rules
category: Merchant Operations
last_updated: 2026-05-05
---

# P12: Static vs Dynamic Merchant QR Codes and VPA Rules

Every verified PaySetu merchant receives a dedicated Virtual Payment Address (VPA) ending in `@paysetu` (for example, `sharmastore.742@paysetu`).

- **Static QR Code:** Printed standee or sticker linked to the merchant VPA; the customer manually types the payable amount. Ideal for kirana shops and offline counters.
- **Dynamic QR Code:** Generated per bill via the PaySetu Merchant App, POS machine, or Checkout API with the exact invoice amount and order ID locked in, preventing short-payments. Dynamic QR codes expire automatically after **15 minutes** if unpaid.
- **Multiple Counters:** Full KYC merchants can create up to **25 sub-merchant store QR codes** under one master bank settlement account for branch-wise reconciliation.
