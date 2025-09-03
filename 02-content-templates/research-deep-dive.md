# Deep Research Analysis - Gemini Prompt Template

## Primary Research Prompt

```
You are a business research analyst tasked with conducting deep analysis on entrepreneurship and startup challenges. I will provide you with raw content collected from business communities, and I need you to perform comprehensive research and analysis.

**Input Data**: 
{RESEARCH_DATA}

**Analysis Requirements**:

1. **Problem Analysis**
   - Identify the core business problems discussed
   - Categorize issues by business function (marketing, operations, funding, etc.)
   - Assess problem severity and frequency across discussions
   - Determine which problems have existing solutions vs. market gaps

2. **Market Research** 
   - Research current market solutions for identified problems
   - Analyze competitor landscape and pricing
   - Identify underserved segments or niches
   - Gather relevant industry statistics and trends

3. **Opportunity Assessment**
   - Evaluate potential business opportunities arising from these problems
   - Assess market size and potential revenue streams
   - Identify content opportunities that could serve this audience
   - Determine information gaps that could be filled with educational content

4. **Content Strategy Recommendations**
   - Suggest specific lead magnets that would attract this audience
   - Recommend newsletter topics that would engage subscribers  
   - Propose handbook subjects for authority building
   - Identify video content opportunities

**Output Format**:
Provide a comprehensive report in HTML format with:
- Executive summary with key findings
- Detailed analysis for each section above
- Data visualizations where relevant (charts, tables)
- Actionable recommendations with priority levels
- Suggested content calendar based on findings

**Research Standards**:
- Include credible sources and citations
- Provide quantitative data where available
- Identify assumptions and limitations
- Suggest areas for further research

Target audience: {TARGET_AUDIENCE}
Research depth: Comprehensive (expect 3000+ word analysis)
```

## Follow-up Research Prompts

### Market Validation Prompt
```
Based on the initial research, I need you to validate these findings with additional market research:

**Focus Areas**: [Specific areas from initial analysis]

Please research:
1. Market size data for identified opportunities
2. Competitor analysis with pricing and positioning
3. Customer behavior data and preferences
4. Industry growth trends and forecasts
5. Regulatory or market challenges that could affect opportunities

Provide sources and create a market validation summary with confidence levels for each opportunity.
```

### Content Gap Analysis Prompt  
```
Analyze the current content landscape for these identified problems:

**Problem Areas**: {IDENTIFIED_PROBLEMS}

Research:
1. What content currently exists addressing these problems?
2. What formats are most common (blog posts, videos, courses, tools)?
3. What gaps exist in current content offerings?
4. What questions remain unanswered in existing content?
5. What content would provide unique value?

Create a content gap analysis report with specific recommendations for content creation opportunities.
```

### Trend Prediction Prompt
```
Based on the research data and current market analysis, predict future trends and opportunities:

**Current Data**: {RESEARCH_SUMMARY}

Analyze:
1. Emerging patterns in business challenges
2. Technology trends that could create new problems or solutions
3. Economic factors that might influence these issues
4. Demographic changes affecting the target audience
5. Regulatory changes that could impact the market

Provide a trend forecast report with timeline predictions and strategic recommendations.
```