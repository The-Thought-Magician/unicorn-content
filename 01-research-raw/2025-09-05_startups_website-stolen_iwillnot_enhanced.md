# How my website got stolen and de-indexed (I will not promote)

## Post Information
**Source**: https://reddit.com/r/startups/comments/1n9kdh8/how_my_website_got_stolen_and_deindexed_i_will/
**Subreddit**: r/startups
**Author**: u/Independent-Fun-7152
**Posted**: 2025-09-05T23:26:49

## Engagement Metrics
**Score**: 4 (75% upvoted)
**Comments**: 4
**Relevance Score**: 2.0

## Post Content
Honestly I’m still confused over this situation.

A couple months ago I made the landing page for my app. I let it set while I finished up the product, but one day I decided to look up my app’s name to see how it was doing on Google search.

What I saw next shocked me. I didn’t see my site, but I saw another one with the exact same title and description as mine. At first I thought it was some title scraper. whatever. When I clicked on it though I saw that they completely copied my site. Same background, same text, same stripe link, same copyright info at the bottom too funny enough!

I looked up the domain’s IP and finally found out what happened when it matched my server IP. They simply pointed their domain to my server and my server complied, serving all its pages on the attacker’s domain.

I quickly fixed this issue by fixing my nginx configuration to block all domains except the real site from serving pages. I should’ve known better but the MVP wasn’t even out yet. The idea someone would mirror my site didn’t even cross my mind.

Even though I fixed the issue and the mirror site displays nothing the damage was done. The site’s copied over metadata is baked into Google’s system. Whenever I try to get my page indexed Google thinks I’m the one cloning the site! I tried contacting them but their automated systems still think my website is the clone.

The last thing I’ll try is to open up my server to allow the cloned site to display my site again and then report the clear copyright violation at the expense of having another site still display my app while Google (slowly) fixes the issue. Now that my app is out hopefully others clicking on the link can boost my page’s credibility as well.

I definitely learned to prioritize security no matter how early I am with my projects and hope my story helps others avoid this issue!

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.0

---
*Enhanced scraping with business relevance analysis*
