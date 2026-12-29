# Trading demos: `lite`, `standard` and `strict`

Three worked examples of what the skills write, one for each profile. New here? Read [From a Jira ticket to production](local-to-production.md), which follows one ticket through every step.

<p align="center">
  <img src="demo-trading-profiles.gif" alt="The checks run on the standard demo: requirements, design, story and staging plan pass, then the production plan is refused because its tests and sign-offs are still pending" width="100%">
</p>
<p align="center"><em>Real output from the checks. <a href="demo-trading-profiles.mp4">Watch as a video</a></em></p>

## What is real and what is invented
- **Real:** the files pass the kit's structure, story and staging-plan checks. Facts about brokers and laws carry a link and the date they were checked. The gate messages shown here are actual output.
- **Invented:** the products, tickets, teams, `example.com` links, and the existing code cited in the impact files.
- **Pending:** nothing was built. So no file claims a test result, a drill, an approval or a sign-off, and the release gate refuses each demo. Expect the same in your own project until people supply them.

This is not legal or investment advice. Read the broker's current terms and ask counsel before you build something like it.

## The three demos
| | [`lite`](lite/) | [`standard`](standard/) | [`strict`](strict/) |
|---|---|---|---|
| Product | A read-only Trading 212 watchlist on the owner's computer | Alpaca paper orders, confirmed by the trader | Portfolio, risk, orders and AI filing summaries across brokers |
| Who uses it | One person, their own account | Customers in the US | Customers in the UK, the EU and the US |
| Main danger | A leaked key, or a request that trades | Sending an order twice | Data in the wrong region, or using a broker without its approval |
| Brokers | Trading 212, two GET paths | Alpaca, live trading off | Alpaca paper on. Interactive Brokers and Trading 212 off until they agree in writing |
| Requirements and design items | 8 and 7 | 16 and 22 | 24 and 30 |
| Jira story | [T212-101](lite/delivery/stories/T212-101.md) | [TAE-204](standard/delivery/stories/TAE-204.md) | [FIN-301](strict/delivery/stories/FIN-301.md) |
| Confluence draft | [Watchlist](lite/docs/confluence/watchlist.md) | [Order confirmation](standard/docs/confluence/order-confirmation.md) | [Multi-broker analysis](strict/docs/confluence/multi-broker-analysis.md) |
| Release | [1.0.0](lite/ops/releases/1.0.0.md) | [Staging](standard/delivery/releases/2027.01-staging.md), [production](standard/delivery/releases/2027.01-production.md) | [Staging](strict/delivery/releases/2027.02-staging.md), [production](strict/delivery/releases/2027.02-production.md) |
| Operations files | None needed | [2 files](standard/ops/) | [6 files](strict/ops/) |

## Diagrams
Each `.drawio.png` is a normal picture that also holds its draw.io source. Open it in [draw.io](https://app.diagrams.net) to edit it.

**`lite`: components**

![Components of the watchlist](lite/docs/diagrams/architecture.drawio.png)

**`standard`: confirming an order**

![Sequence of confirming an order](standard/docs/diagrams/order-confirmation.drawio.png)

**`strict`: components**

![Components of the multi-broker product](strict/docs/diagrams/architecture.drawio.png)

**`strict`: data model**

![Data model of the multi-broker product](strict/docs/diagrams/data-model.drawio.png)

## Try one yourself
Start in the root of this repository. The demo folders hold only documents, so the installer adds the scripts and skills to your copy.

```sh
cp -R docs/demos/standard /tmp/demo-standard
python3 scripts/install.py --target /tmp/demo-standard
cd /tmp/demo-standard
python3 scripts/check_requirements.py
python3 scripts/check_design.py
python3 scripts/check_delivery.py --story TAE-204
python3 scripts/check_delivery.py --release 2027.01 --to staging
```

Each check prints a line starting with `OK`. Next, read the files and confirm them yourself. An agent can't run these two:

```sh
python3 scripts/confirm_requirements.py --profile standard
python3 scripts/confirm_design.py
```

Use the profile that matches the demo. Until you confirm, the gates assume `strict`, so for `lite` and `standard` they also list files that only `strict` needs.

Last, ask the release gate. It refuses, and lists the test results and sign-offs that people still have to supply:

```sh
python3 scripts/check_release.py --gate --release 2027.01
```

For the other demos, use story `FIN-301` and release `2027.02` (`strict`), or story `T212-101` and release `1.0.0` (`lite`, which has no staging plan).

## Where the facts come from
- [Broker API terms and limits](../../domains/trading/broker-apis.md)
- [Country rules](../../domains/trading/countries.md)
- [Jira and Confluence access](../../policies/atlassian.md)
