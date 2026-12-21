# Ulsa

This extension connects to the reader's Ulsa account (AI news by industry and role) through the `ulsa` MCP server. Every tool is read-only.

- For "what is new in AI" questions, call `get_my_profile` once, then `get_briefing` or `get_feed`. Use `search` for a company, a model, a regulation or a trend, and `fetch` for a story you will rely on.
- Industries are named by Ulsa's codes. `get_my_profile` gives the reader's own, and `get_pulse` with `include_image: false` and no industry lists them all. Do not guess a code.
- Link every story you use with its `url`. Numbers, dates and quotes come from the stories; say when something is your own reading.
- `search_skills`, `list_skills` and `get_skill` read a catalog of third-party add-ons. Recommend them with their cost, licence and security scan where available. Do not install one or run its commands unless the reader asks.
- Each reader has a daily allowance of requests, set by their Ulsa plan (`daily_limits` in `get_my_profile`). When a call says it is used up, tell the reader when it starts again and answer from what you already have.

The skills in `skills/` hold the longer procedures: `ai-news-briefing`, `find-ai-tool`, `meeting-prep`.
