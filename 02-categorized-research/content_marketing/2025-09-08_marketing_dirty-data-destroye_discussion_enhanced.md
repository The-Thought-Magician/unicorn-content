# How dirty data destroyed our SMS campaign ROI (and how we fixed it)

## Post Information
**Source**: https://reddit.com/r/marketing/comments/1nbypu6/how_dirty_data_destroyed_our_sms_campaign_roi_and/
**Subreddit**: r/marketing
**Author**: u/No-Justice-666
**Posted**: 2025-09-08T20:21:25

## Engagement Metrics
**Score**: 9 (91% upvoted)
**Comments**: 3
**Relevance Score**: 9.1

## Post Content
Been running performance marketing for an e-commerce brand. Last quarter launched an ambitious SMS campaign targeting 50k opted-in users. Budget was $12k, expected solid returns based on industry benchmarks of 25:1 ROI for SMS.

Reality check: Campaign flopped hard.  
Delivery rates were terrible (67% instead of expected 95%), engagement was pathetic, and we burned through budget with minimal conversions. Initially blamed messaging or timing, but something felt off.  
Deep dive revealed the ugly truth: our customer database was contaminated. Thousands of invalid numbers from:

* Typos during checkout (customers rushing)
* International formats causing routing issues
* Disconnected lines from 2+ year old signups
* Fake numbers from promo abuse

The wake-up call: We were essentially throwing money at non-existent phones.  
Started implementing proper data hygiene using an sms api with verification features. Now we validate every number before adding to campaigns:

* Real-time format checking
* Carrier lookup and routing validation
* Line status verification
* Geographic compliance checks

3 months later:  
  
Delivery rates: 67% → 94%  
Click-through rates: 2.1% → 8.3%  
Campaign ROI: 3:1 → 23:1  
Customer acquisition cost down 58%  
  
Fellow marketers: How do you handle data quality? SMS is unforgiving - one bad list can kill your sender reputation forever. Clean data isn't just nice-to-have anymore, it's survival.

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
