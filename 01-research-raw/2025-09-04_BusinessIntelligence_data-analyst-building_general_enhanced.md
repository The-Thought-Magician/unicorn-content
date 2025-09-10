# Data analyst building ML model in business team. Is this data scientist just gatekeeping/ being territorial or am I missing something?

## Post Information
**Source**: https://reddit.com/r/BusinessIntelligence/comments/1n88cgm/data_analyst_building_ml_model_in_business_team/
**Subreddit**: r/BusinessIntelligence
**Author**: u/tongEntong
**Posted**: 2025-09-04T12:08:28

## Engagement Metrics
**Score**: 5 (66% upvoted)
**Comments**: 6
**Relevance Score**: 2.0

## Post Content
Hi All,

Ever feel like you’re not being *mentored* but being *interrogated*, just to remind you of your “place”?

I’m a data analyst working in the *business* side of my company (not the tech/AI team). My manager isn’t technical. Ive got a bachelor and masters degree in Chemical Engineering. I also did a 4-month online ML certification from an Ivy League school, pretty intense.

**Situation:**

* I built a Random Forest model on a business dataset.
* Did stratified K-Fold, handled imbalance, tested across 5 folds.
* Getting \~98% precision, but recall is low (20–30%) expected given the imbalance (not too good to be true).
* I could then do threshold optimization to increase recall &amp; reduce precision

I’ve had 3 meetings with a data scientist from the “AI” team to get feedback. Instead of engaging with the model validity, he asked me these 3 things that really threw me off:

&gt;*1. “Why do you need to encode categorical data in Random Forest? You shouldn’t have to.”*

&gt;\-&gt; i believe in scikit-learn, RF expects numerical inputs. So encoding (e.g., one-hot or ordinal) is usually needed.

&gt;*2.“Why are your boolean columns showing up as checkboxes instead of 1/0?”*

&gt;\-&gt;Irrelevant?. That’s just how my notebook renders it. Has zero bearing on model validity.

&gt;*3. “Why is your training classification report showing precision=1 and recall=1?”*

&gt;\-&gt;Isnt this obvious outcome? If you evaluate the model on the same data it was trained on, Random Forest can perfectly memorize, you’ll get all 1s. That’s textbook overfitting no. The real evaluation should be on your test set.

When I tried to show him the **test data classification report (which obviously didnt return all 1s)**, he refused and insisted training eval shouldn’t be all 1s. Then he basically said: *“If this ever comes to my desk, I’d reject it.”*

So now I’m left wondering: Are any of these points legitimate, or is he just nitpicking/ sandbagging/ mothballing knowing that i'm encroaching his territory? (his department has track record of claiming credit for all tech/ data work) Am I missing something fundamental? Or is this more of a gatekeeping / power-play thing because I’m “just” a data analyst, what do i know about ML?

&gt;Eventually i got defensive and try to redirect him to explain what's wrong rather than answering his question. His reply at the end was:  
“Well, I’m voluntarily doing this, giving my generous time for you. I have no obligation to help you, and for any further inquiry you have to go through proper channels. I have no interest in continuing this discussion.”

I’m looking for both:

**Technical opinions**: Do his criticisms hold water? How would you validate/defend this model?

**Workplace opinions**: How do you handle situations where someone from other department, with a PhD seems more interested in flexing than giving constructive feedback?

Appreciate any takes from the community both data science and workplace politics angles. Thank you so much!!!!

`#RandomForest #ImbalancedData #PrecisionRecall #CrossValidation #WorkplacePolitics #DataScienceCareer #Gatekeeping`

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.0

---
*Enhanced scraping with business relevance analysis*
