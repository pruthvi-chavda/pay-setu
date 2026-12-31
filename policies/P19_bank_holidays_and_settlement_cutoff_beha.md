---
id: P19
title: Bank Holidays and Settlement Cutoff Behavior
category: Settlements
last_updated: 2026-04-20
---

# P19: Bank Holidays and Settlement Cutoff Behavior

Because PaySetu uses IMPS and 24x7 NEFT rails for merchant settlements, most T+1 payouts complete even on Sundays and public holidays.

- **Daily Cutoff Time:** **11:59 PM IST**. Transactions authorized at 12:00 AM IST or later fall into the next calendar day's settlement cycle.
- **High-Value RTGS/NEFT Exceptions:** Single batch settlements exceeding **₹5,00,000** routed via specific regional cooperative banks may pause on **2nd Saturdays, 4th Saturdays, and RBI national bank holidays**, settling at 09:00 AM IST on the next bank working day.
- **Settlement Bank Account Change:** Changing the linked bank account requires a fresh penny-drop check and imposes a **24-hour payout cooling hold** for fraud prevention.
