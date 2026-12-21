# Changelog

## 1.0.2

- The MCP server's instructions now state facts only, so the skills carry the usage guidance they used to give:
  - `ai-news-briefing`: read the profile when the answer should fit the reader's industry, role or language; the briefing for "what's new", the feed to browse, search for something specific; fetch a story before relying on a card; cite stories with their `url` and outlets from `sources`; nothing can change the account, so saving and following happen on ulsa.ai.
  - `meeting-prep`: `get_pulse` and `get_share_card` return a picture: show it, or give its `image_url`.
  - `find-ai-tool` already said to search, then read an entry before recommending it, and never to install it unasked.

## 1.0.1

- The description now covers both AI news and the skills catalog, and says "security scan where available": not every catalog entry has a scan.
- `find-ai-tool` says when an entry has no scan, and picks the candidates that fit the task most closely.
- ChatGPT listing: new short and long descriptions, keywords and capabilities; the review's negative test cases now say what should happen.

## 1.0.0

First release.

- The Ulsa MCP server for Claude, ChatGPT, Codex, Cursor, Gemini CLI and the MCP Registry.
- Three skills: `ai-news-briefing`, `find-ai-tool`, `meeting-prep`.
