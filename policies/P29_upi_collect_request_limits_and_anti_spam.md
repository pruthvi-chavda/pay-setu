---
id: P29
title: UPI Collect Request Limits and Anti-Spam Controls
category: Security & Access
last_updated: 2026-05-15
---

# P29: UPI Collect Request Limits and Anti-Spam Controls

To prevent collect-request phishing scams, PaySetu enforces strict NPCI rules on incoming and outgoing payment requests:

- **P2P Collect Cap:** Peer-to-peer collect requests are strictly capped at **₹2,000 per transaction** and a maximum of **5 collect requests per day** per sender.
- **Verified Merchant Collect:** Only Full KYC merchants with whitelisted MCC codes may send collect requests above ₹2,000 (up to ₹1,00,000).
- **Spam Blocking:** Users can tap **Decline & Block** on any suspicious collect request; VPAs accumulating more than 5 unique user spam blocks within 24 hours are automatically suspended from sending collect requests across PaySetu.
