# security tooling is driving me insane anyone else?

## Post Information
**Source**: https://reddit.com/r/devops/comments/1ncxa89/security_tooling_is_driving_me_insane_anyone_else/
**Subreddit**: r/devops
**Author**: u/No-Garbage-2899
**Posted**: 2025-09-09T22:33:21

## Engagement Metrics
**Score**: 19 (91% upvoted)
**Comments**: 9
**Relevance Score**: 3.9

## Post Content
ok so our security setup is kinda driving me nuts but in like a funny way at this point. every morning i open slack and theres just this wall of alerts from our scanners and honestly its become entertainment

yesterday got a "CRITICAL SQL INJECTION VULNERABILITY" alert that had me panicking for like 10 minutes until i realized it was flagging a console.log statement. literally just logging a user id lmao. meanwhile some sketchy npm package was probably mining bitcoin on our servers and none of the tools noticed

we had this incident last week where a dependency was making unauthorized api calls and stealing data. classic supply chain attack right? none of our fancy static analysis caught it because technically the code wasnt "vulnerable" it was just doing exactly what it was designed to do which happened to be malicious

the funniest part is security keeps asking us to patch like 200 different packages and when i dig into it half of them arent even used in production. our bundle analyzer shows theyre not imported anywhere but the scanner found them in node\_modules so obviously we need to drop everything and update

dont get me wrong i love security and all that but feels like were optimizing for the wrong metrics here. static analysis is great for catching coding mistakes but has zero visibility into whats actually happening at runtime. We're basically flying blind when it comes to actual threats

Anyone else dealing with this or have we just configured everything wrong? 

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
