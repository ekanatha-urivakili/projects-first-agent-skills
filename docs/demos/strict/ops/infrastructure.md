# Infrastructure

## Controls
| Control | How it is done | Owner |
|---|---|---|
| plan before apply | the pipeline posts the plan on the pull request; a second person from the platform team approves that exact plan | platform team |
| least privilege | one role for each service and region; the US role can't read EU data or keys; access reviewed every 3 months | security team |
| policy check | rules stop public storage, databases without encryption, and EU data stores outside the EU | platform team |
| cost change | estimate on the pull request; over 500 USD a month needs the finance lead | platform team |
| state protection | encrypted, versioned storage for each region, with a lock; only the pipeline can read it | platform team |

## Scaling and limits
Each region runs 3 to 12 copies of the gateway. Operations is alerted at 9 copies and at 80% of the monthly budget. All copies leave through one address for each region, so the Interactive Brokers limit is counted together (IR-1).
