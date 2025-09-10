# Does anyone use GA4 &amp; Reddit Ads? Here's a discrepancy in clicks, conversions, and tracking

## Post Information
**Source**: https://reddit.com/r/ecommerce/comments/1ncf9je/does_anyone_use_ga4_reddit_ads_heres_a/
**Subreddit**: r/ecommerce
**Author**: u/PODpartner_Co
**Posted**: 2025-09-09T10:31:12

## Engagement Metrics
**Score**: 2 (100% upvoted)
**Comments**: 6
**Relevance Score**: 3.9

## Post Content
**There are 3 biggest issues I have been troubled with for a week**

**1. Clicks &amp; Page Views Discrepancy**

We are observing a significant gap between the number of clicks on our Reddit ads and the page views recorded in both the Reddit Event Manager and GA4.

**Problem:** Our dashboard shows approximately 900 clicks, but the Reddit Event Manager only records around 200 page views. GA4 also shows a different number of page views from Reddit sources.

**Question:** Does anyone know how a page view is calculated in Event Manager? Does a page view count only after a user successfully loads the landing page? Or does it also include subsequent page views from the same user on my website?

**2. Missing Purchase Value**

While the purchase count is correct, the monetary value is not being registered. I made a test order, GA4 shows its purchase ID and Value, but no numbers show on Reddit dashboard

**Problem:** Our Reddit Event Manager shows the correct count for purchase events, but the corresponding monetary value is always missing.

**Evidence: made a test order**

The Reddit Pixel Helper confirms that the purchase event is firing correctly with its parameters (including the value) on our site. GA4 is also correctly tracking the purchase event and its associated value, indicating that our website's tracking is working. For example, I see 10+ purchases in the Event Manager, but the total value is $0.00.

**3. GA4 UTM Tracking Issues**

Here's also facing a major data gap in UTM tracking.

**Problem:** Some of my ad clicks are not being properly attributed to our UTM parameters in GA4.

**Example:** For one campaign, the Reddit dashboard shows over 900 clicks. In GA4, when filtering by Reddit as the source, I only see around 233 page views, which aligns with the Event Manager's number (224 page visits).

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
