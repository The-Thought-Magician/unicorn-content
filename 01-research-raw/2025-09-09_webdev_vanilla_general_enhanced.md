# Vanilla JS/HTML in 2025: What’s the Best Way to Build a Web App Without React, Vue, or Svelte?”

## Post Information
**Source**: https://reddit.com/r/webdev/comments/1ncgxw1/vanilla_jshtml_in_2025_whats_the_best_way_to/
**Subreddit**: r/webdev
**Author**: u/Siref
**Posted**: 2025-09-09T12:00:39

## Engagement Metrics
**Score**: 88 (79% upvoted)
**Comments**: 141
**Relevance Score**: 10.0

## Post Content
I’ve been asked to build a KYC system. We’ll start with a small MVP:

* Collect user info,
* Store it in a database,
* Include basic authentication.

I've been debating with the right stack - especially for the frontend.

I love the DX of frameworks like Next.js, React Router, Solid, Svelte, and Astro. But they all ship extra JavaScript that users don’t need. For a little-to-no-interactive small app, that feels like overkill.

(I love the snapiness of a mimialminimal JS-free site!) 

I’m debating:

* **Qwik**: It's a framework. But, minimal JS is shipped to the browser. I'm unsure if it’s easy for new teammates to pick up or it becomes too niche (Remember we're in a B2B setting and long term support matters)
* **HTMX**: I like it a lot, but then my head starts spinning with the details:
   * **Minification** – What tool should I use? Vite/Rollup expect a single entry file, but I’d need something that handles JS per path. Gulp could work, but that means writing my own build pipeline.
   * **Components** – Frameworks like React/Svelte make components simple and give me SSR. With Web Components (even with Lit), I run into issues like Flash of Unstyled Content (FOUC). There are SSR options for Web Components, but I haven’t tried them yet.
   * **Critical CSS** – I’d like to extract and inline important CSS for faster loads.



I once tried Go + HTMX, but I went back to Remix because:

* components in HTMX felt too verbose,
* I had to manage a full build system,
* orchestrating JS file loads was painful.





I’d love to “go back to the platform” (just HTML + JS), but all the old problems come back.



I’m sure I’m missing something. Any ideas?

## Business Analysis
**Opportunity Type**: problem_solution
**Engagement Multiplier**: 2.0

---
*Enhanced scraping with business relevance analysis*
