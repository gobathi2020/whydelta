# WhyDelta

**See what moved, and why.** Click any number and find which channel, audience, product or campaign changed it.

![Clicking cost per order shows what caused the increase](docs/images/delta.png)

> **Unofficial demo.** Campaigns are written for a Flipkart-style shop. This project is not affiliated with or endorsed by Flipkart. All data is synthetic.

## The problem

A normal dashboard says cost per order went up by 34%. The next question is always "why?", and answering it means hours of filtering and pivot tables. By then the meeting is over.

WhyDelta answers it in a few clicks. A founder can read the one-line summary, and an analyst can keep drilling.

## How it works

1. **Upload** the one-time (CO), recurring (CR) and journey (CJ) files. They are read in your browser and never sent anywhere.
2. **Overview** compares every metric with the last period: orders, cost, CTR, conversion, cost per order and more.
3. **Click any number.** Delta Explorer opens and breaks the change into parts.
4. **Keep clicking.** For example: cost per order, then WhatsApp, then an audience, then the campaign.
5. **Export** the story as an editable PowerPoint.

## What makes it different

- **It tells "worse" from "more".** If cost per order rose, did WhatsApp perform worse, or did you send more of the expensive channel? Those need different fixes, so each change is split into a **rate effect** and a **mix effect**.
- **The parts add up.** Every channel's contribution sums exactly to the total change, with nothing left unexplained. Tests check this.
- **It shows which step broke.** A cost change is split across sending cost, delivery, clicks and conversion.
- **It says it in words.** Example from the demo data: *"CPO increased from ₹111.51 to ₹149.17. By channel, the largest contributor was WhatsApp (56% of the change), mostly its own CPO moving."*
- **It compares fairly.** Use last month, the same dates, or a 3, 6 or 12 month average, so one unusual month doesn't mislead you.

![Drilling into WhatsApp shows each audience's share of the change](docs/images/drill.png)

## Main pages

| Page | Question it answers |
| --- | --- |
| Overview | What changed? |
| Delta Explorer | Why did it change? |
| Comparisons, Month on Month | Where else did it change? |
| Journeys | Which step of an automated journey is weak? |
| Storyboard | Can I get a first draft of the explanation? |
| Review Report | Can I send this as a PowerPoint? |

All 11 pages, filters and formulas: [docs/PAGES.md](docs/PAGES.md). The maths, with a worked example: [docs/METHOD.md](docs/METHOD.md).

## Run it

```bash
npm install
npm run dev
```

Open http://127.0.0.1:5180. A year of demo data is included (36,364 rows). **December has a planted problem.** See if you can find it, then check the worked example.

To use your own files, drop them on the **Data** page. They last for the session, and the page lists missing columns and unreadable dates. To load files every time, put them in `public/data/`.

## Tests

```bash
npm test
```

25 tests check the formulas, that contributions add up, that dates are read day first, and that the planted problem can be found.

## Limits

It shows where a number moved, not why customers behaved differently. Uploaded files are not saved between sessions.

## Code

`src/lib/metrics.js` holds the formulas and the split, `src/lib/data.js` reads the files, and `src/pages/` has one file per page.

Built with React, Vite and Recharts. I designed the analysis and checked the numbers, and used AI coding tools to write much of the code. See [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md).

## Related projects

- [Campaign Ops Hub](https://github.com/gobathi2020/campaign-ops-hub): plan and launch campaigns
- [CRM Analytics Dashboard](https://github.com/gobathi2020/crm-analytics-dashboard): see what worked
