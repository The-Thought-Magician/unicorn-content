# Analysing Priority zones in my Area with unprecise home adresses

## Post Information
**Source**: https://reddit.com/r/datascience/comments/1nbxzs0/analysing_priority_zones_in_my_area_with/
**Subreddit**: r/datascience
**Author**: u/samushusband
**Posted**: 2025-09-08T19:54:03

## Engagement Metrics
**Score**: 10 (82% upvoted)
**Comments**: 8
**Relevance Score**: 1.3

## Post Content
hello, My project analyzes whether given addresses fall inside "Quartiers Prioritaires de la Politique de la Ville "(QPV). It uses a GeoJSON file of QPV boundaries(available on the gorvernment website) and a geocoding service (Nominatim/OSM) to convert addresses into geographic coordinates. Each address is then checked with GeoPandas + Shapely to determine if its coordinates lie within any QPV polygon. The program can process one or multiple addresses, returning results that indicate whether each is located inside or outside a QPV, along with the corresponding zone name when available. This tool can be extended to handle CSV databases, produce visualizations on maps, or integrate into larger urban policy analysis workflows. " 

BUUUT . 

here is the ultimate problem of this project , Home addresses in my area (Martinique) are notoriously unreliable if you dont know the way and google maps or Nominatim cant pinpoint most of the places in order to be converted to coordinates to say whether or not the person who gave the adress is in a QPV or not.  when i use my python script on adresses of the main land like paris and the like it works just fine but our little island isnt as well defined in terms of urban planning. 

can someone please help me to find a way to get all the streets data into coordinates and make them match with the polygon of the QPV areas ? thank you in advance

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
