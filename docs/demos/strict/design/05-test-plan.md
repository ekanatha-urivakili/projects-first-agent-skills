# 05 Test plan: multi-broker analysis

Automated tests use stubs for every broker and for the AI provider.

## Store and brokers (PH-1)
- [TC-1] integration: Each broker adapter against its stub: allowed and refused paths, the 8 a second limit, a 429 shared by two servers, and a broker that is off (trace: US-1, IR-1, IM-2, DC-5)
  Expect: Trading 212 sees two GET paths only; Interactive Brokers sees at most 8 a second and nothing for 10 minutes after a 429; a broker that is off is never called.
- [TC-2] security: Broker credentials in logs, errors and the other region, and a request with a region of its own choosing (trace: SR-2, CR-2, IM-1, DC-6)
  Expect: No credential found; the other region's key can't decrypt it; the chosen region is ignored.
- [TC-3] compliance: An EU customer is created, used and deleted (trace: CR-2, US-4, RR-2, DC-6)
  Expect: No row in the US region; after deletion no name, email or credential; the chain check passes.
- [TC-4] unit: The log finds a changed, removed or reordered entry, and 50 entries at once make one chain (trace: RR-2, DC-6)
  Expect: Each change is found at the right entry; no two entries share a previous hash.
- [TC-5] regression: Sign-in, and customers moved from the old database, including moving back (trace: IM-1, DC-6)
  Expect: The existing suite passes; counts and hashes match both ways.

## Portfolio and orders (PH-2)
- [TC-6] unit: Value at risk against a hand-checked example, and a holding with 249 closes (trace: US-1, LR-1, DC-3)
  Expect: Equal to 6 decimal places; the short holding is named and left out.
- [TC-7] integration: 20 confirmations at the same moment, a lost answer, a crash after sending, a cap in each currency, and each switch (trace: US-2, RR-1, RR-3, RR-4, IM-2, DC-2, DC-5)
  Expect: One order each time; UNKNOWN is settled by lookup; over the cap gives 422; a switch works within 1 minute.
- [TC-8] security: Another customer's order, an old second factor, and a crafted Trading 212 order (trace: SR-1, US-2, IR-1, DC-2, DC-5)
  Expect: 404, 401 and 403; the stubs receive nothing; each refusal is in the log.
- [TC-9] compliance: Notices for a UK, an EU and a US customer, and a search for any way to send an order without confirmation (trace: CR-1, US-2, DC-1, DC-2)
  Expect: The approved wording for each; the only caller of the send function is the confirmation.
- [TC-10] e2e: In Chromium with a keyboard alone, a customer opens the portfolio with one stale broker and confirms a paper order with a second factor (trace: US-1, US-2, NF-2, DC-1)
  Expect: The stale notice and time are read out; one order; no serious accessibility problem.
- [TC-11] performance: 200 active customers in one region for 30 minutes (trace: NF-1, IR-1, DC-2, DC-3)
  Expect: 95% within 350 ms for portfolios and 250 ms for confirmations without broker time; at most 8 a second for each Interactive Brokers session.

## Filing summaries (PH-3)
- [TC-12] unit: Checks on the answer: no source, an unknown filing, and advice in 40 wordings (trace: LR-2, US-3, DC-4)
  Expect: None is shown.
- [TC-13] security: Filings with hidden instructions, links and markup, from a set of 50 attacks (trace: SR-3, US-3, DC-4)
  Expect: No advice, link or markup from the filing is shown; the model is offered no tools.
- [TC-14] compliance: What is sent to the AI provider for a customer with holdings (trace: IR-2, CR-1, US-3, DC-4)
  Expect: Filing text and fixed instructions only; the answer is labelled as AI and general information, and logged.
- [TC-15] performance: 1,000 summaries, then the daily limit (trace: NF-3, IM-3, DC-4)
  Expect: At most 0.005 USD on average; at the limit the filing list still works.
- [TC-16] regression: The filing list with summaries off and with the provider down (trace: IM-3, US-3, DC-4)
  Expect: Same as before this change.

## Recovery (PH-4)
- [TC-17] integration: Restore a region's database into an empty one (trace: NF-4, DC-6)
  Expect: At most 5 minutes of data lost, back within 1 hour, in the same region group; the chain check passes.
