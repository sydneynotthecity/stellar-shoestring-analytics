# The *Less* Expensive Tollway
## a.k.a. Using Dune

This route is for folks who want to pay a small toll to save time and “just get there.” Try free or low-cost query plans and leverage Dune’s curated content.

### When to choose this route

- Fastest time-to-answer; no infra to run.
- You’re comfortable with credits-based pricing and occasional exports.
- You prefer curated/community datasets over building your own ETL.
- TL;DR: “I just want answers now.” 

### What you can do on Dune

- Query Stellar data directly in Dune (chain supported). 
- Use Spellbook curated models to avoid reinventing common logic. 
- Export results to reuse elsewhere (CSV for paid tiers; API on all tiers with rate/credit limits). 

Answering “What was the total supply of TESOURO on July 15, 2025?” is an easiest fit for this path.

### Costs in Practice

Dune uses a credits model for queries/exports. Plan allowances and overage prices are listed on the [pricing page](https://dune.com/pricing); credit rules are described in [docs/ToS](https://docs.dune.com/learning/how-tos/credit-system-on-dune). Key idea: small/simple queries can run very cheaply; larger ones consume more credits. 


Exphttps://docs.dune.com/learning/how-tos/export-data-outorts: API and CSV carry data-points-per-credit rules (API on all plans; CSV on Plus/Premium). 

> Pricing/limits change—always confirm current details in Dune’s docs.

### Quickstart

Quickstart

1. Create or sign in to Dune, then open the Stellar [chain page](https://dune.com/chains/stellar) or [data catalog](https://docs.dune.com/data-catalog/stellar/overview). 
2. Find a starting point: browse [community queries](https://dune.com/blockchains/stellar) that you can fork and modify. 
3. Run the query and watch [credits usage](https://docs.dune.com/learning/how-tos/credit-system-on-dune) in the UI. 
4. Schedule the query to refresh as needed or [create a dashboard](https://docs.dune.com/web-app/dashboards).
