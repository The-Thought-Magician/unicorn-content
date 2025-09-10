# I tested whether a $12 VPS (1 core, 2 GB RAM) could survive the Reddit Hug of Death

## Post Information
**Source**: https://reddit.com/r/devops/comments/1nca5vn/i_tested_whether_a_12_vps_1_core_2_gb_ram_could/
**Subreddit**: r/devops
**Author**: u/IntelligentHope9866
**Posted**: 2025-09-09T05:02:59

## Engagement Metrics
**Score**: 197 (89% upvoted)
**Comments**: 48
**Relevance Score**: 2.3

## Post Content
I run tiny indie apps on a $12 box. On a good day, I get \~300 visitors.  
But what if I hit Reddit’s front page? Could my box survive the *hug of death*?

So I load tested it:

* Reads? 100 RPS with no errors.
* Writes? Fine after enabling WAL.
* Search? Broke… until I switched to SQLite FTS5.

Full write-up (with graphs + configs): [https://rafaelviana.com/posts/hug-of-death](https://rafaelviana.com/posts/hug-of-death)

TL;DR:   
 \- Even a $12 VPS can take a punch.  
  \-  you don’t need Kubernetes for your MVP.

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 2.3

---
*Enhanced scraping with business relevance analysis*
