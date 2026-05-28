# Product Brief: Marketing Performance Intelligence Tool
**Version:** 1.0 (Scoping Document)  
**Author:** [Your Name]  
**Date:** [Today's Date]

---

## 1. The Problem

Every time a client or internal team member asks *"how is our marketing performing across channels right now, and where should we be focusing?"* — the answer requires manual effort.

Someone opens multiple tools (Google Ads, Meta Business Manager, Google Analytics, etc.), pulls numbers from each, and stitches them into a response. The process is:

- **Inconsistent** — the answer looks different depending on who does it
- **Slow** — it takes longer than it should for a routine question
- **Fragile** — if the person who usually does it is unavailable, the question goes unanswered
- **Not scalable** — as the number of client brands grows, this problem compounds

There is no single source of truth. There is no standard format. And there is no way for someone new to the team to answer this question confidently without being walked through it manually.

---

## 2. The Goal

Build an internal tool that allows any team member — regardless of how long they have been on the team — to answer the core question in under two minutes, with consistent, trustworthy output.

**The question the tool answers:**  
*"How is this brand's marketing performing across channels right now, and where should we be focusing?"*

---

## 3. Who This Is For

**Primary user (v1): Internal analysts and account managers.**

The immediate pain is felt by the people who are asked this question regularly and currently have to do the manual work. Solving for them first also validates the data model and interaction design before exposing anything to clients.

**Not in scope for v1: Client-facing access.**

Clients have different trust, formatting, and access control requirements. Attempting to serve both audiences in v1 will slow the build and blur the design decisions. A client-facing view is a natural v2.

---

## 4. What the Tool Does (v1 Scope)

### Core Feature: The Performance Snapshot

A single-screen view that answers the core question for one brand at a time.

It shows:

| Section | What It Displays |
|---|---|
| **Channel Overview** | Key metrics per channel (e.g. spend, clicks, conversions, CTR) for the current period |
| **Period Comparison** | How each metric compares to the previous equivalent period (e.g. last 7 days vs the 7 days before that) — shown as a simple up/down delta |
| **Focus Signal** | One highlighted callout: the channel showing the biggest drop or the worst return, with a plain-language label (e.g. "Paid Search spend is up 18% but conversions are down 12% — worth investigating") |
| **Last Refreshed** | A clear timestamp showing when the data was last pulled, so users know exactly how fresh it is |

### Interaction Model

- User opens the tool and selects a brand
- The snapshot loads immediately — no configuration required
- Data refreshes on a defined schedule (e.g. every morning at 8am)
- User can manually trigger a refresh if needed

---

## 5. Where the Data Comes From

The team will not change their existing tools. The tool must pull from what is already in use.

**Assumed data sources (to be confirmed with team):**

| Channel | Likely Source |
|---|---|
| Paid Search | Google Ads API |
| Paid Social | Meta Marketing API |
| Web Analytics | Google Analytics 4 API |
| Email (if applicable) | Mailchimp / Klaviyo API |

**If direct API access is not immediately feasible**, a fallback approach for v1 is a structured Google Sheet that team members update on a defined schedule. This is less automated but gets the tool working fast and builds confidence in the format before investing in API integrations.

**Data reliability note:** Every data point in the tool must show its source and timestamp. If a channel fails to load, the tool should say so clearly rather than show stale or missing data silently.

---

## 6. What Makes Users Trust It

Trust is the hardest thing to build and the easiest to lose. The following principles guide the design:

- **Timestamps everywhere** — users must always know how old the data is
- **Source labels** — every metric shows where it came from (e.g. "via Google Ads API")
- **Explicit failure states** — if a data source is unavailable, the tool says so rather than hiding it
- **No invented numbers** — the tool shows what the data says, not what it predicts or infers (predictions are a v2+ feature)
- **Consistency** — the same question asked on Monday and Thursday should produce the same format of answer, just with updated numbers

---

## 7. What Is Explicitly NOT in v1

These are deliberate exclusions, not oversights.

| Excluded Feature | Reason |
|---|---|
| Client-facing access | Different UX, access control, and trust requirements. Adds scope without validating the core |
| AI-generated recommendations | Adds complexity and risk of wrong advice before data quality is proven |
| Custom date range pickers | Adds UI complexity. Fixed periods (last 7 days, last 30 days) are sufficient for v1 |
| Multi-brand comparison view | Single-brand focus keeps the data model clean and the UI readable |
| Alerts and notifications | Useful, but not needed to answer the core question. Natural v2 addition |
| Historical trend charts | Good to have, not essential. Snapshot comparison covers the key need in v1 |
| Export to PDF or slides | Manual workaround is acceptable for v1; automation adds scope |

---

## 8. Simplest Useful Version

If the team had one week to ship something, it would be this:

> A shared internal dashboard (e.g. a Notion page, a simple web app, or even a Google Sheet with a defined format) that is updated every morning with the previous day's performance across channels, shows a delta vs the prior period, and flags the one channel that needs attention.

It does not need to be beautiful. It needs to be consistent, current, and trusted.

---

## 9. What I Would Revisit With More Time

- **Speak directly with 2–3 team members** who currently answer this question manually. Their exact workflow would sharpen the data model and surface edge cases I have not anticipated.
- **Audit the actual tools in use** before committing to API integrations. Some tools have better API coverage than others; some may already export to a shared location.
- **Define "focus signal" more precisely.** The logic for surfacing the one channel to pay attention to needs input from someone who understands the business priorities — it is not purely a data question.
- **Explore whether a Slack bot format** might serve the team better than a dashboard. If the question is asked conversationally, the answer might land better in the same medium. Worth testing.

---

## 10. Success Criteria for v1

The tool is working if:

- Any team member can answer the core question in under 2 minutes without opening another tool
- The answer is the same regardless of who runs it
- Users trust the numbers enough to share them in a client call without double-checking manually
