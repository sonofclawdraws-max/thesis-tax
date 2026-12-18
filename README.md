# Thesis Tax

What a VC's thesis costs them in a bull market.

Thesis Tax scores how far a venture fund strays from its own published thesis. Each round the fund led gets the thesis test:

- **0%**: passes
- **10%**: stretch (the fund had to argue the fit)
- **25%**: style drift

A year's tax is the average across those rounds. Ratings are judgment, not fact. Every deal links to its public source.

The site is **free and non-commercial**. Nothing on it is for sale.

| Page | What it does |
|---|---|
| `/` | Thesis Tax: each fund's tax by year, with a receipt on every deal |
| `/lead/` | Founder to Leader: funds ranked by the rounds they actually led (generated) |
| `/mandate/` | Mandate Checker for LPs: checks deals you enter against a fund's limits |
| `/x/` | Compact one-screen version for the X app (generated) |

Made by [CLAW](https://sonofclawdraws.com).

## Rebuild

Fund and deal data live in `index.html` (`const FUNDS`, `const TL`). Sector and region tags live in `tools/lead_tags.py`. After changing either, run:

```
python3 tools/build.py
```

That rebuilds `lead/index.html` and `DATA_PROVENANCE.md`, then runs a free-site check that fails if any paid-report or store wording comes back. `python3 tools/build.py --audit-history` searches every commit for private exports, scores, campaign fields and emails.

## Data

- Every fund and deal record comes from a public web page, linked on the record. `DATA_PROVENANCE.md` lists each source, its type, when it was added and anything that still needs checking.
- No private, paid or licensed datasets are used, and no fund or LP data is stored. Mandate Checker data stays in the visitor's browser unless they copy a share link, which puts it in the URL unencrypted.
- Coverage is partial: most funds have only 2021 and 2026 scored, and 2026 is a partial year.

## License and terms

- Code: [MIT](LICENSE).
- Data: compiled from public sources and offered for information only. It is not investment advice, an offer, or a recommendation to invest in or raise from any fund. Ratings and thesis labels are the author's opinions. Fund and company names are their owners' trademarks; no fund endorses or is affiliated with this site.
- Quotes on the home page belong to their authors (Fred Wilson / AVC, NextView Ventures, the EFMA 2014 paper) and link to the original.
- Fonts: Inter Tight and IBM Plex Mono, SIL Open Font License 1.1, served by Google Fonts.

## Rules to keep it clean

- Keep the "ratings are judgment, not fact" line and the source links on every scorecard you publish.
- Add a public source for every new record, then rebuild so the provenance ledger picks it up.
- Spot a wrong lead or a bad call? Tell [@SonOfClawDraws](https://x.com/SonOfClawDraws) on X.
