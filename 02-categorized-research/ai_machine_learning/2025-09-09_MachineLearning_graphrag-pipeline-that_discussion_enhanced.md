# [D] Graphrag  pipeline that runs entirely locally with ollama and has full source attribution

## Post Information
**Source**: https://reddit.com/r/MachineLearning/comments/1ncq2yg/d_graphrag_pipeline_that_runs_entirely_locally/
**Subreddit**: r/MachineLearning
**Author**: u/BitterHouse8234
**Posted**: 2025-09-09T18:00:09

## Engagement Metrics
**Score**: 15 (90% upvoted)
**Comments**: 1
**Relevance Score**: 6.5

## Post Content
I built a Graph RAG pipeline (VeritasGraph) that runs entirely locally with Ollama (Llama 3.1) and has full source attribution.

I've been deep in the world of local RAG and wanted to share a project I built, VeritasGraph, that's designed from the ground up for private, on-premise use with tools we all love.

My setup uses Ollama with llama3.1 for generation and nomic-embed-text for embeddings. The whole thing runs on my machine without hitting any external APIs.

The main goal was to solve two big problems:

Multi-Hop Reasoning: Standard vector RAG fails when you need to connect facts from different documents. VeritasGraph builds a knowledge graph to traverse these relationships.

Trust &amp; Verification: It provides full source attribution for every generated statement, so you can see exactly which part of your source documents was used to construct the answer.

One of the key challenges I ran into (and solved) was the default context length in Ollama. I found that the default of 2048 was truncating the context and leading to bad results. The repo includes a Modelfile to build a version of llama3.1 with a 12k context window, which fixed the issue completely.

The project includes:

The full Graph RAG pipeline.

A Gradio UI for an interactive chat experience.

A guide for setting everything up, from installing dependencies to running the indexing process.

GitHub Repo with all the code and instructions: https://github.com/bibinprathap/VeritasGraph

I'd be really interested to hear your thoughts, especially on the local LLM implementation and prompt tuning. I'm sure there are ways to optimize it further.

Thanks!  

## Business Analysis
**Opportunity Type**: problem_solution
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
