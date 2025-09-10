# Are there any truly open semantic layers?

## Post Information
**Source**: https://reddit.com/r/BusinessIntelligence/comments/1m91zyy/are_there_any_truly_open_semantic_layers/
**Subreddit**: r/BusinessIntelligence
**Author**: u/Other-Mall-1452
**Posted**: 2025-07-25T15:20:29

## Engagement Metrics
**Score**: 8 (90% upvoted)
**Comments**: 12
**Relevance Score**: 3.6

## Post Content
A little background - I'm hoping to build a BI stack in which all infra and business logic can be defined/managed without reliance on a paid SAAS offering. I should be able to write open source code and have it work with whatever cloud/applications/destinations/etc that I choose to onboard.

I feel like I've found great fits for everything up until the semantic/metric layer.

Snowflake, PowerBI, etc all have well functioning features in the space, but all of them are tightly coupled to paid SAAS tools. I really appreciate what dbt core enables at a data modeling layer, and I was hopeful that MetricFlow could be similarly helpful for defining metrics without forcing me to pay for specific tooling. But every MetricFlow integration I've seen relies on dbt cloud, which is really unfortunate given how expensive it is and how it is otherwise unnecessary it is for me.

To date, I end up defining metrics as dbt macros and using them as needed within persisted aggregate models. It leaves a lot to be desired.

Is there any hope for a functional semantic layer that truly open and has significant support from consuming applications?

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.8

---
*Enhanced scraping with business relevance analysis*
