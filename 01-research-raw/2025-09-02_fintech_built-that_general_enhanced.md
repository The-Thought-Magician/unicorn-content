# I built an AI that does deep research on Polymarket bets

## Post Information
**Source**: https://reddit.com/r/fintech/comments/1n6uxrm/i_built_an_ai_that_does_deep_research_on/
**Subreddit**: r/fintech
**Author**: u/Yamamuchii
**Posted**: 2025-09-02T20:40:10

## Engagement Metrics
**Score**: 3 (100% upvoted)
**Comments**: 0
**Relevance Score**: 6.5

## Post Content
We all wish we could go back and buy Bitcoin at $1. Since we can’t, I built something (in 7hrs at an Openai hackathon last weekend) to make sure we don't miss out on the next one.

**Polyseer** is an open-source AI deep-research app for prediction markets. You paste a Polymarket URL and it returns a fund-grade report: thesis, opposing case, evidence-weighted probabilities, and a clear YES/NO with confidence. Citations included.

I came up with this idea because I’d seen lots of similar apps where you paste in a url and the AI does some analysis, but was always unimpressed by how “deep” it actually goes. This is because these AIs dont have realtime access to vast amounts of information, so I used GPT-5 + Valyu search for that. I was looking for a use-case where pulling in 1000s of searches would benefit the most, and the obvious challenge was: **predicting the future.**

**What it does:**

* **Real research, not vibes:** multi-agent system researches *both* sides
* **Fresh sources:** pulls live data via Valyu’s search
* **Bayesian updates:** evidence is scored (A/B/C/D) and aggregated with correlation adjustments
* **Readable:** verdict, key drivers, risks, and a quick “what would change my mind”

**How it works (in a lot of depth)**

* **Polymarket intake:** Pulls the market’s question, resolution criteria, current order book, last trade, liquidity, and close date. Normalizes to implied probability and captures metadata (e.g., creator notes, category) to constrain search scope and build initial hypotheses.
* **Query formulation:** Expands the market question into multiple search intents: primary sources (laws, filings, transcripts), expert analyses (think tanks, domain blogs), and live coverage (major outlets, verified social). Builds keyword clusters, synonyms, entities, and timeframe windows tied to the market’s resolution horizon.
* **Deep search (Valyu):** Executes parallel queries across curated indices and the open web. De‑duplicates via canonical URLs and similarity hashing, and groups hits by source type and topic.
* **Evidence extraction:** For each hit, pulls title, publish/update time, author/entity, outlet, and key claims. Extracts structured facts (dates, numbers, quotes) and attaches simple provenance (where in the document the fact appears).
* **Scoring model:**
   * Verifiability: Higher for primary documents, official data, attributable on‑the‑record statements; lower for unsourced takes. Penalises broken links and uncorroborated claims.
   * Independence: Rewards sources not derivative of one another (domain diversity, ownership graphs, citation patterns).
   * Recency: Time‑decay with a short half‑life for fast‑moving events; slower decay for structural analyses. Prefers “last updated” over “first published” when available.
   * Signal quality: Optional bonus for methodological rigor (e.g., sample size in polls, audited datasets).
* **Odds updating:** Starts from market-implied probability as the prior. Converts evidence scores into weighted likelihood ratios (or a calibrated logistic model) to produce a posterior probability. Collapses clusters of correlated sources to a single effective weight, and exposes sensitivity bands to show uncertainty.
* **Conflict checks:** Flags potential conflicts (e.g., self‑referential sources, sponsored content) and adjusts independence weights. Surfaces any unresolved contradictions as open issues.
* **Output brief:** Produces a concise summary that states the updated probability, key drivers of change, and what could move it next. Lists sources with links and one‑line takeaways. Renders a pro/con table where each row ties to a scored source or cluster, and a probability chart showing baseline (market), evidence‑adjusted posterior, and a confidence band over time.

**Tech Stack**

* Next.js (with a fancy unicorn studio component)
* Vercel AI SDK (agent orchestration, tool-calling, and structured outputs)
* Valyu DeepSearch API (for extensive information gathering from web/sec filings/proprietary data etc)

I built the core functionality and app in just 7hrs for an OpenAI hackathon last weekend, with the goal to put an incredibly powerful, but also genuinely useful, tool into the world.

The code is public: [repo](https://github.com/yorkeccak/Polyseer)

Hosted a version here as well: [website](https://www.polyseer.xyz)

Curious what people think and what else would you want in the report, or any other features like realtime alerts, “what to watch next,” auto-hedge ideas - or how to improve the Deep Research algorithm?

## Business Analysis
**Opportunity Type**: market_opportunity
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
