---
name: ai-news-briefing
description: Brief the user on what changed in AI for their industry or role, today or this week, from Ulsa's stories, and turn it into concrete next steps. Use when the user asks what is new or what changed in AI, wants an AI news briefing, digest or catch-up, asks about AI news in a field such as marketing, law, finance, HR or software, or asks what to do about recent AI changes.
---

# AI news briefing

Answer "what changed in AI, and what should I do about it" from Ulsa's stories, not from memory.

## Steps

1. Call `get_my_profile` once. It gives the reader's industry and role, the industries they follow (each with its code) and their language; use it whenever the answer should fit those. A field the user names ("for marketing") wins over the profile.
2. Find the industry code. The codes are Ulsa's own (for example `finance_accounting`). If the field is not in the profile, `get_pulse` with `include_image: false` and no industry lists every industry with its code. Never guess a code.
3. Pick the period from the question:
   - "today", "this morning": `today`
   - "this week", "lately", "recently": `last-7-days`
   - "last week": `last-week`
   - one date: `day` with `day` set to that date
4. For "what's new", call `get_briefing` with `scope` set to the industry code, to `all` (every industry), or to `for_you` (the reader's own mix), and the period. For a longer list call `get_feed` with the same scope and period; with the two week periods, `sort: "top"` gives the biggest stories first. To look for something specific (a company, a model, a regulation, a trend), call `search` instead.
5. Search and feed results are short cards. Call `fetch` with the `id` of each story you will build advice on before relying on its details, figures or sources. The full story has the key points, the numbers, and why it matters to this reader's role. Two or three stories are usually enough. If a story does not open, work from its card and say so.
6. If the user asked how busy things are or how fast they move, add `get_pulse` for that industry. It returns a picture as well; pass `include_image: false` when the numbers are enough.

## The answer

- Lead with the two to five changes that matter most to this reader. One or two sentences each, each pointing to the story's page on Ulsa.
- Cite each story by its page on Ulsa, and name the original outlets from its `sources` when it matters (a contested claim, a number, a quote).
- Then what to do: concrete actions, each tied to a story, sized to the time frame the user gave ("on Monday", "this quarter").
- Keep Ulsa's facts and your advice apart. Numbers, dates and quotes come from the stories. The advice is yours: say so.
- Do not fill gaps from memory. If Ulsa has nothing on a point, say that.

## Saving and following

Nothing here can change the reader's account. To save a story, follow an industry or edit their profile, the reader does it on Ulsa's website or app.

## Daily limits

Every reader has a daily allowance of requests, set by their Ulsa plan (`plan` and `daily_limits` in `get_my_profile`). A refusal with the code `mcp.rate_limited` means it is used up: tell the reader when it starts again, answer from what you already have, and do not turn it into a pitch.
