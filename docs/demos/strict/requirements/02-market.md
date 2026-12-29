# 02 Market Research — Multi-Broker EU/UK/US Trading Analysis Engine

Checked 2026-12-28 via `domains/trading/broker-apis.md` and `domains/trading/countries.md`.

## Broker API capability & legal boundary matrix
| Broker | Region | Automated orders on own account | Multi-user third-party app | Data display / AI training | Engine mode |
|---|---|---|---|---|---|
| **Trading 212** | UK / EU | **Not allowed** with limited/no human input (cl. 4.2a) | Needs prior written consent (cl. 6.3) | Not allowed (cl. 7.1); beta Invest/ISA data not real-time | **Strictly Read-Only Analytics** |
| **Interactive Brokers** | US / UK / EU | Trading API offered; 50 req/s per user (10 via CP Gateway; HTTP 429 = 10-min block) | Own trading use only for market data | No posting to chats/drives; no passing on models trained on IBKR data | **Read + Human-Confirmed Order Staging** |
| **Alpaca** | US | Trading API offered | Needs OAuth + Alpaca approval (written approval if commercial) | Own account via Connect OAuth | **Read + Human-Confirmed Order Staging (Feature-Gated)** |
| **Saxo OpenAPI** *(future)* | EU / UK | Allowed for direct clients on own account | Personal app is for owner only | Not checked (deferred) | Out of scope for v1 |

## Differentiation
Unlike generic signal bots that ignore broker ToS and FCA/ESMA copy-trading rules, this engine enforces broker capability policies in code (`capability_policy`) so disallowed actions (such as order submission on Trading 212 or auto-execution without per-trade user approval) are structurally impossible.
