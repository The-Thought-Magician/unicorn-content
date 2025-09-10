# What is the best practice to work with raw client data which will need to be updated several times in the coming months?

## Post Information
**Source**: https://reddit.com/r/consulting/comments/1n1r9q0/what_is_the_best_practice_to_work_with_raw_client/
**Subreddit**: r/consulting
**Author**: u/TrickyElephant
**Posted**: 2025-08-27T19:53:21

## Engagement Metrics
**Score**: 34 (91% upvoted)
**Comments**: 25
**Relevance Score**: 5.4

## Post Content
Dear consulting colleagues,

Imagine you get an employee list from the client (extracted from multiple HR systems) which has errors and missing data. The client is asking HR in each country to double check the extration data to make it complete and error-free. This processs could take weeks. What is the best practice to start working on your analysis with raw data that is still going to change?

I was thinking to:

* Tab 1: raw data extracts, which I can copy paste over when new data comes in.
* Tab 2: Same layout as the raw data (colums) and unique identifiers of the employees but keep everything else empty. Here, I can add values that should be used instead of the values from the raw data extract. E.g., employee 000005 department should be Sales instead of HR, so I fill in Sales in this tab, keep everything else empty
* Tab 3: 'updated raw data' which copies all the raw data from Tab 1 except if there is a value found in Tab 2, then take the value from Tab 2.

This way, I can edit the raw data as needed without changing it. And as better data extracts come in, I can just copy paste that in without overwriting or losing all the manual edits.

Is this best practice or are there better ways to do it?



## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.8

---
*Enhanced scraping with business relevance analysis*
