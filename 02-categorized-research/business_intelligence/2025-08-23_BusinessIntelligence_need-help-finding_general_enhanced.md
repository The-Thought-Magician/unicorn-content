# Need help finding solution for large pdf data extract

## Post Information
**Source**: https://reddit.com/r/BusinessIntelligence/comments/1myggqd/need_help_finding_solution_for_large_pdf_data/
**Subreddit**: r/BusinessIntelligence
**Author**: u/Designer-Serve-5140
**Posted**: 2025-08-23T23:31:56

## Engagement Metrics
**Score**: 4 (84% upvoted)
**Comments**: 15
**Relevance Score**: 5.4

## Post Content
Hi friends,

I'm conducting some research into sex offenders, but am having issues with my datasets. Unfortunately, neither the web database nor the database export you can request are totally accurate. The web database has duplicate persons, incorrect persons, fictional persons etc. and the database export is missing roughly 50% of the relevant info I need.

As the first part of my (amended) project, I now have to extract approximately 2400 pages of a sex-offender list so that it can be further cleaned, enriched etc. For reference, here's what the document looks like. Aside from a large box of text at the beginning of the document, the rest of the document is formatted like this with the exception being aliases which are labeled as alias beneath the date of conviction and lists all aliases.

https://preview.redd.it/psom0jajsukf1.png?width=1114&amp;format=png&amp;auto=webp&amp;s=bd11685f3d86a917f30905bd53b6f6e42962162d

2500 pages of that...

I've tried using some solutions like AWS Textract and Tableau, but AWS wasn't able to accurately obtain details from this list and the document  format prevents Tableau from helping.

For reference, the important parts of this list and what I need to extract to an excel spreadsheet are the name, date of birth, address, city, zip, and county. The rest of the information on this list, including the offense and aliases aren't important.

So, do you have any ideas/guidance you can offer me on this topic? Unfortunately, I've already blown most of my money on just getting the datasets, so any solutions you offer would have to be relatively inexpensive. To be honest, if one of you has the expertise and willingness to do this, I would be willing to pay to get this taken care of.

Doing it by hand also isn't an option as just pulling from this dataset alone would take about 6-7 weeks, not to mention comparing it to the two other datasets...

  
Edit:

So I got tabula to partially work, I found out a part of the issue was just that copying was disabled on the original PDF, however as the fields that need to be extracted are in different areas of the pdf on each page and can be of different lengths, tabula wasn't helpful...

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.8

---
*Enhanced scraping with business relevance analysis*
