# Thesis Tax

What a VC's thesis costs them in a bull market.

Thesis Tax scores how far a venture fund strays from its own published thesis. Each round the fund led gets the thesis test:

- **0%**: passes
- **10%**: stretch (the fund had to argue the fit)
- **25%**: style drift

A year's tax is the average across those rounds. Ratings are judgment, not fact. Every deal links to its public source.

First result: Union Square Ventures paid **15%** in 2021 and **9%** in 2026.

Made by [CLAW](https://sonofclawdraws.com).

---

## Put it online with GitHub Pages (about 5 minutes)

1. Sign in to GitHub as **sonofclawdraws-max**.
2. Click **+** (top right), then **New repository**. Name it `thesis-tax`, set it to **Public**, and click **Create repository**.
3. Click **uploading an existing file**. Drag in `index.html` and `README.md`, then click **Commit changes**.
4. Go to **Settings**, then **Pages** in the left menu. Under **Branch**, choose `main` and `/ (root)`, then click **Save**.
5. Wait a minute or two. The site goes live at:
   **https://sonofclawdraws-max.github.io/thesis-tax/**

## Turn on the "Get a full report" button

The button stays hidden until you add a payment link.

1. Make the link:
   - **Stripe (recommended):** in your Stripe Dashboard, go to **Payment Links**, create a product called "Thesis Tax report," set your price, and copy the link.
   - **Or Shopify:** add a digital product called "Thesis Tax report" and copy its product page link.
2. In GitHub, open `index.html` and click the pencil icon to edit.
3. Find this line near the bottom:
   `const REPORT_URL='';`
   Paste your link between the quotes, like this:
   `const REPORT_URL='https://buy.stripe.com/your-link';`
4. Click **Commit changes**. The button shows up a minute later.

When someone pays, Stripe or Shopify emails you. You score their fund in the app and send the report.

## Rules to keep it clean

- GitHub Pages hosts the free app only. Payments happen on Stripe or Shopify, never on the GitHub page.
- Keep the "ratings are judgment, not fact" line and the source links on every scorecard you publish.
