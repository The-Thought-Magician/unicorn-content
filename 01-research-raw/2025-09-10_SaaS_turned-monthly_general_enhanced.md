# I turned a Friend’s Monthly Invoice Data-Entry Grind into a Tiny SaaS — stack, pipeline, and lessons learned

## Post Information
**Source**: https://reddit.com/r/SaaS/comments/1nd4pa0/i_turned_a_friends_monthly_invoice_dataentry/
**Subreddit**: r/SaaS
**Author**: u/ccoussa717
**Posted**: 2025-09-10T04:23:55

## Engagement Metrics
**Score**: 1 (100% upvoted)
**Comments**: 0
**Relevance Score**: 9.1

## Post Content
A friend spends hours each month copying vendor invoices into a spreadsheet—vendor, dates, line items, tax, totals. I looked for a tool that would output **structured rows** (not just OCR text) and didn’t find a good fit, so I built one. Sharing the build notes and what actually helped in case it’s useful to other founders tackling document → data problems.

# Tech Stack (kept simple to ship quickly)

* **Next.js (App Router)** for UI + API routes
* **shadcn/ui + Tailwind CSS** for fast, consistent components
* **Clerk** for auth &amp; subscriptions
* **Convex** for data + background jobs (queueing, retries, status)
* **Railway** for hosting (needed Linux packages for `pdfcairo`)
* **Cloudflare** for DNS/proxy/redirects
* **PostHog** for product analytics

# Pipeline (high-level)

1. **PDF intake &amp; sanity checks** → render with `pdfcairo` when vector→image helps OCR consistency.
2. **OCR + model extraction** → return normalized JSON to the schema above (handles multi-line items, tax lines, mixed currencies).
3. **Post-processing** → currency/locale normalization, number parsing, totals reconciliation (“sum(lines) ≠ total”), confidence score.
4. **Export** → CSV/XLSX with stable columns.
5. **Light review queue** only when confidence &lt; threshold.

# What helped

* **One canonical sheet** avoided downstream “just add this column” chaos.
* **Batching** (weekly folder) beats trickle-processing and reduces context switching.
* **QC filters** catch 90% of weirdness fast (`qty = 0 OR line_total = 0`).
* **Vendor fingerprints** (very light) let me reuse mappings &amp; reduce token spend.

# Tradeoffs / open edges

* **Layout variance** (discount lines, tax-inclusive vs tax-exclusive) still causes misses.
* **Scans** are measurably noisier than digital PDFs; OCR quality gates everything.
* **Locales** (1.000,50 vs 1,000.50) require early, careful normalization.
* **Cost control**: cache known vendors; skip LLM when a deterministic rule works.

# If you’re building similar:

* Decide your **non-negotiable columns** up front; everything else becomes metadata.
* Keep a **confidence score** and make it visible—people trust automation more when they can see which items may need a glance.
* Start with **XLSX/CSV exports** before you wire live Sheets connectors; easier to support.

—

Originally built here (context only, not a sales pitch): [**https://convertpdfinvoice.com**](https://convertpdfinvoice.com?utm_source=chatgpt.com)

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
