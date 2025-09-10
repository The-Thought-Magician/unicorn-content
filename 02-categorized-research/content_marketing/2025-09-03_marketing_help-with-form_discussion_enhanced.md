# Help with GA4 Form Submit Tracking (GTM Setup Problem)

## Post Information
**Source**: https://reddit.com/r/marketing/comments/1n7ahzh/help_with_ga4_form_submit_tracking_gtm_setup/
**Subreddit**: r/marketing
**Author**: u/SocialNoel
**Posted**: 2025-09-03T09:49:45

## Engagement Metrics
**Score**: 1 (100% upvoted)
**Comments**: 5
**Relevance Score**: 3.9

## Post Content
https://preview.redd.it/2j98a91r7xmf1.jpg?width=772&amp;format=pjpg&amp;auto=webp&amp;s=10d3f5680f667253829ce6c15551533ae799d7c0

Hi marketers,  
I’m trying to implement GA4 tracking for a form submit event using Google Tag Manager. My current tag setup uses a GA4 event (form\_submit DLV - event) and the trigger fires on projectForm submit with these conditions:

* \_event equals gtm.formSubmit
* DLV - event equals gtm.formSubmit
* DLV - formId equals projectForm
* \_triggers matches RegEx (\^$|(,|)674360\_93($|,))

However, the tag isn’t firing and there are no messages where the tag fired.  
Can anyone spot what might be missing or wrong in the trigger/conditions? Should I change anything in the GTM or the event setup?

The reason for not firing before was AJAX issues. So had asked the developer to add this piece:

&lt;script&gt;

// Make sure dataLayer exists

window.dataLayer = window.dataLayer || \[\];

// Add event listener

document.getElementById("submitBtn").addEventListener("click", function() {

dataLayer.push ({

event:

"gtm. formSubmit",

formId:

'projectForm"

});

&lt;/script&gt;

&lt;script&gt;

$(document).ready(function () {



Any tips for reliable GA4 form submit tracking would be hugely appreciated!   
Thanks!

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
