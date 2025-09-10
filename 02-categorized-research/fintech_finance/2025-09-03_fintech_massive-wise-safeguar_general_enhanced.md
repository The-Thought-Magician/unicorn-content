# 🚨 MASSIVE WISE SAFEGUARDING FLAW 🚨 (TransferWise) sent paycheck to a deleted bank account. Should not be possible.

## Post Information
**Source**: https://reddit.com/r/fintech/comments/1n7ewm5/massive_wise_safeguarding_flaw_transferwise_sent/
**Subreddit**: r/fintech
**Author**: u/notmyrealname010101
**Posted**: 2025-09-03T13:31:51

## Engagement Metrics
**Score**: 1 (100% upvoted)
**Comments**: 1
**Relevance Score**: 1.3

## Post Content
A paycheck was sent via Wise using only the recipient’s email + name. That means the funds first landed in a Wise balance.

Instead of staying in the balance or going to the active linked bank account (which had been tested successfully), Wise automatically forwarded the money to a bank account that was deleted from the profile months ago. That bank account is closed and no longer exists.

This is not some weird edge case — it’s a fundamental safeguarding failure. In any competent financial system, if a payout account is deleted:
	•	The reference should be nulled or marked inactive.
	•	Transfers should never be able to touch it again.
	•	Historical payout data should live in an archive silo, separate from any logic that executes live transfers.

The fact that Wise still routed funds there shows:
	•	They’re holding on to hidden “auto-transfer” rules even after deletion.
	•	Their execution pipeline doesn’t validate whether a payout account is actually active.
	•	Their historical records appear to be mixed into their live data instead of being isolated.

That’s basic CRUD hygiene. Any junior dev knows you don’t let deleted references sit live in scope. The absence of validation here is staggering.

And if this fundamental safeguard is missing, what else isn’t there?
	•	Are there other stale references that could accidentally or maliciously trigger transfers?
	•	How robust are their data integrity checks across currencies and regions?
	•	If a dangling account reference can move a paycheck, could other “ghost data” be abused in ways customers can’t see?

Wise is a regulated financial institution. They are obligated to safeguard client funds and only move money into active, authorized accounts. Routing into a deleted account is a regulatory safeguarding breach.

TL;DR: Wise sent a paycheck into a deleted, closed account. That should be literally impossible. This isn’t just a bug — it’s a sign of a deeper systemic safeguarding and security failure. If they missed something this basic, what else is missing under the hood?

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
