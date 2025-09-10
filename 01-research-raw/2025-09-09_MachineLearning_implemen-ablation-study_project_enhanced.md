# [P] Implementation and ablation study of the Hierarchical Reasoning Model (HRM): what really drives performance?

## Post Information
**Source**: https://reddit.com/r/MachineLearning/comments/1ncdt5o/p_implementation_and_ablation_study_of_the/
**Subreddit**: r/MachineLearning
**Author**: u/krychu
**Posted**: 2025-09-09T08:59:47

## Engagement Metrics
**Score**: 49 (99% upvoted)
**Comments**: 7
**Relevance Score**: 2.6

## Post Content
I recently implemented the [Hierarchical Reasoning Model](https://arxiv.org/abs/2506.21734) (HRM) for educational purposes and applied it to a simple pathfinding task. You can watch the model solve boards step by step in the generated animated GIF.

HRM is inspired by multi-timescale processing in the brain: a slower H module for abstract planning and a faster L module for low-level computation, both based on self-attention. HRM is an attempt to model reasoning in latent space.

To understand a bit better what drives the performance I ran a small ablation study. Key findings (full results in the README):

* The biggest driver of performance (both accuracy and refinement ability) is training with more segments (outer-loop refinement), not architecture.
* The two-timescale H/L architecture performs about the same as a single-module trained with BPTT.
* Notably, H/L still achieves good performance/refinement without full BPTT, which could mean cheaper training.

Repo: [https://github.com/krychu/hrm](https://github.com/krychu/hrm)

This is of course a limited study on a relatively simple task, but I thought the results might be interesting to others exploring reasoning models.

The findings line up with the ARC Prize team's analysis: [https://arcprize.org/blog/hrm-analysis](https://arcprize.org/blog/hrm-analysis)

Below two examples of refinement in action: early steps explore solution with rough guesses, later steps make smaller and smaller corrections until the full path emerges:

[20x20 board](https://i.redd.it/i1qi4l2vs3of1.gif)

[30x30 board](https://i.redd.it/j6fpueovs3of1.gif)



## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
