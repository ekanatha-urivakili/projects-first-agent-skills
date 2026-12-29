# 02 Market: multi-broker analysis

Checked 29 December 2026.

| Broker | Orders from a program | Other people using our app | Limits that change the design | Our mode |
|---|---|---|---|---|
| Trading 212 | Not allowed with limited or no human input, cl. 4.2a ([terms](https://trading212.com/legal-documentation/API-Terms_EN.pdf)) | Prior written consent, cl. 6.3. Commercial services prohibited, cl. 4.2a | Limits for each endpoint, counted for the account ([docs](https://docs.trading212.com/api)) | Read only, off until a written agreement |
| Interactive Brokers | Offered | Compliance approval in each region, then an agreement ([docs](https://www.interactivebrokers.com/campus/ibkr-api-page/web-api-trading/)) | 10 requests a second for each session; going over can block **our IP address** for 10 minutes ([docs](https://www.interactivebrokers.com/docs/web-api/trading/usage-and-availability/pacing-limitations)) | Off until approved |
| Alpaca | Offered | OAuth, and Alpaca's approval for live trading ([docs](https://docs.alpaca.markets/us/docs/about-connect-api)) | OAuth with `state`; no PKCE or refresh token documented ([docs](https://docs.alpaca.markets/us/docs/using-oauth2-and-trading-api)) | Paper in this release |

The Interactive Brokers block matters most: customers share our IP address, so one busy customer could cut off all of them.

What we do differently: the rules of each broker are data that one component enforces, so a new screen can't bypass them.
