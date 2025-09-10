# How we do SEO in 2025 as small team

## Post Information
**Source**: https://reddit.com/r/juststart/comments/1k9xajy/how_we_do_seo_in_2025_as_small_team/
**Subreddit**: r/juststart
**Author**: u/tiln7
**Posted**: 2025-04-28T14:45:04

## Engagement Metrics
**Score**: 19 (81% upvoted)
**Comments**: 3
**Relevance Score**: 13.0

## Post Content
I wanted to share some SEO tips on what we have been focusing lately to scale our SEO to around 300 daily clicks. Might not seem a lot but we are getting 10% of our revenue through this channel.

Our article producing flow:

**1. Identified target audience**  
\["students", "academics", "researchers", "educators"\]

2. With the help of ChatGPT 4o **came up with a list of 500 topics that are audience searches for online.**  
Prompt:

    {
        role: 'user',
        content: `Generate a strategic ${limit}-day content plan focused on informational keywords that would make excellent blog posts:
    
        WEBSITE DESCRIPTION: 
        ${description}
    
        TARGET AUDIENCE:
        ${targetAudience}
    
        Please create a list of ${limit} informational keyword phrases (2-5 words each) that:
    
        1. Basic industry terminologies and concepts that your target audience needs to understand
        2. Common questions beginners and intermediate users ask about your industry/solutions
        3. "What is," "How to," and "Why" queries related to your field
        4. Fundamental challenges your target audience faces 
        5. General interest topics that your target audience would search for online (20% of keywords)
    
    
        The keywords should:
        - Have clear relevance to at least one target audience segment
        - Represent topics where the organization can demonstrate thought leadership
        - Support top and middle-of-funnel content marketing objectives
        - Naturally lend themselves to informative, valuable blog content
        - Avoid "case studies" keywords
        - If you mention year, use ${currentYear} (e.g. "SEO trends in 2025")
        - Stricly avoid any keywords that are related to specific tools or products (like "how to use [tool], [tool] integration")
        - Include 20% general interest topics that your target audience would be interested in, even if not directly related to your offering (these should still make great blog topics)
    
    
        REQUIREMENTS:-
        - max 2-5 words each keyword
        - english keywords only
        - Please provide only the keyword list without additional information about content formats, outlines, or metrics.
        - Return your response as a valid JSON object with a 'keywords' property
        `,

3. Checked Search Volume (SV) and Keyword Difficulty (KD) for all of these keyowrds. **We filtered out keywords with KD &lt; 30, SV &gt; 100.** we use ahrefs

4. Checked what ranks on Google for those remaining 400+ keywords and **created keyword clusters** (groups) if at least 3 URLs were overlapping. A cluster usually had between 1-5 keywords.

**5. Prioritized those topics by impact** (a combination of SV and KD) and started writing.

**6. Started writing. Our writing process:**

1. We construct outline and article title based on top 3 SERP results (to make sure we comprehensively cover the topic)
2. Article length and H2 structure is also defined based on top 3 results. Some articles have 2 H2s, some have 6-7.
3. We always include statistics, expert quotes and trend data from perplexity and include them in article (got some backlinks also by doing that!)
4. We include FAQ section by feeding article topic into alsoasked portal and see related questions people have. We try to answer the most common.
5. We generate JSON-LD schema using this free tool I found online
6. Meta tags and slugs are done with chatgpt
7. Images are from unsplash / perplexity and flux dev
8. We publish (3-4x per week).

When we run out of content ideas, we generate new ones with openai / claude :)

This is our flow which works nicely for us, hopefully it helps

## Business Analysis
**Opportunity Type**: market_opportunity
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
