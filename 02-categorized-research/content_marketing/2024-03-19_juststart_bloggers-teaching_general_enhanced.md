# Are Bloggers Teaching Us the Wrong Way to Get Amazon Images via the API?

## Post Information
**Source**: https://reddit.com/r/juststart/comments/1biljou/are_bloggers_teaching_us_the_wrong_way_to_get/
**Subreddit**: r/juststart
**Author**: u/pntb
**Posted**: 2024-03-19T14:26:35

## Engagement Metrics
**Score**: 8 (91% upvoted)
**Comments**: 10
**Relevance Score**: 5.2

## Post Content
As you may know, Amazon no longer allows affiliates to get direct image URLs for product images through their SiteStripe program. Late last year, many YouTubers made videos claiming you can simply grab the HTML code with the image from the Amazon site using ScratchPad, and that's all you need. Articles like [this one](https://getlasso.co/can-i-use-amazon-product-images-on-my-affiliate-website/) also suggest this method.

However, this is a misconception and violates Amazon's policies. Here's an excerpt from the PA API Usage Requirements:

&gt;"You will not store or cache Product Advertising Content consisting of an image, but you may store a link to Product Advertising Content consisting of an image for up to 24 hours. You may store other Product Advertising Content that does not consist of images for caching purposes for up to 24 hours, but if you do so you must immediately thereafter refresh and re-display the Product Advertising Content by making a call to PA API or retrieving a new Data Feed and refreshing the Product Advertising Content on your application immediately thereafter."

So Amazon is just saying you can hotlink the image from their servers and have it updated at least once daily. If product images get updated on Amazon's end, hotlinking the old HTML-embedded images violates their policies.

In other words, bloggers who hotlink current Amazon images this way do so at their own risk. Technically, they should verify these images every 24 hours, which they likely aren't doing.

Having Amazon API credentials generated could potentially mitigate some risk, but if Amazon checks and sees no API calls coming with those credentials, it could be grounds for an account ban.

&amp;#x200B;

## Business Analysis
**Opportunity Type**: market_opportunity
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
