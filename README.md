# Ulsa for AI assistants

[Ulsa](https://ulsa.ai) turns each day's AI news into short, sourced stories for professionals, sorted by industry and role. This plugin connects an AI assistant to your Ulsa account, so you can ask it what changed in AI for your work and get answers built on those stories, with links.

It is read-only: the assistant can search and read, and cannot change anything in your account.

```text
What changed in AI for marketing this week, and what should I do on Monday?
Find me a tool for reading contracts and tell me if it is safe to install.
I have a client call tomorrow about AI in recruiting. What should I know?
```

## What is in this repository

| | |
|---|---|
| The server | Ulsa's hosted MCP server at `https://mcp.ulsa.ai/mcp` (Streamable HTTP, OAuth 2.1). Nothing runs on your machine |
| Skills | `skills/ai-news-briefing`, `skills/find-ai-tool`, `skills/meeting-prep`: how an assistant should use the server for those three jobs |
| Manifests | For Claude (the `claude/` folder, which is the whole plugin for Claude, and `.claude-plugin/marketplace.json`), ChatGPT, Codex and other Agent Plugins clients (`plugin.json`, `mcp.json`), Cursor (`.cursor-plugin/`), Gemini CLI (`gemini-extension.json`, `GEMINI.md`) and the MCP Registry (`server.json`) |

The server's own code is not here. This repository holds only what an assistant needs to find and use it.

## Install

You need an Ulsa account ([ulsa.ai](https://ulsa.ai)). The first time the assistant calls Ulsa, your browser opens ulsa.ai, where you sign in and allow the connection. You can end a connection at any time at [ulsa.ai/mcp](https://ulsa.ai/mcp), under Connected agents.

**Claude Code**

```text
/plugin marketplace add ULSA-SP-Z-O-O/ulsa-plugin
/plugin install ulsa@ulsa-ai
```

**Claude (web, desktop, mobile)**: Settings > Connectors > Add custom connector, with the address `https://mcp.ulsa.ai/mcp`.

**ChatGPT**: add Ulsa from the plugin directory if it is listed there, or add a custom connector with the address `https://mcp.ulsa.ai/mcp` where your plan allows it.

**Gemini CLI**

```text
gemini extensions install https://github.com/ULSA-SP-Z-O-O/ulsa-plugin
```

**Cursor**: install the plugin from the marketplace if it is listed there, or add the server to `~/.cursor/mcp.json`:

```json
{ "mcpServers": { "ulsa": { "url": "https://mcp.ulsa.ai/mcp" } } }
```

**VS Code**: add to `.vscode/mcp.json`:

```json
{ "servers": { "ulsa": { "type": "http", "url": "https://mcp.ulsa.ai/mcp" } } }
```

**Any other MCP client**: point it at `https://mcp.ulsa.ai/mcp`. The server supports OAuth with dynamic client registration and PKCE. A client that runs on your own machine can connect with a `localhost` callback; a hosted client's callback address has to be allowed by Ulsa first, so write to us if yours is refused.

## Tools

All twelve tools are read-only.

| Tool | What it answers |
|---|---|
| `search` | Stories by meaning and keywords, with date, industry and kind-of-change filters |
| `fetch` | One story in full: key points, body, numbers, a quote, why it matters to your role, the outlets |
| `find_similar` | Stories closest in meaning to one story |
| `get_briefing` | The briefing of a day or a week: yours, all industries, or one industry |
| `get_feed` | The stories of a period, in Ulsa's order |
| `get_pulse` | The AI Pulse: how much is changing in AI, overall and by industry, with its picture |
| `get_my_profile` | Your industry, role, followed industries and what you told Ulsa about your work |
| `list_saved` | The stories you saved, with your notes |
| `get_share_card` | A story's share card as a picture |
| `search_skills` | Skills, MCP servers and plugins that fit a task |
| `list_skills` | The Skills catalog, with filters |
| `get_skill` | One catalog entry: what it does, how to add it, cost, licence, security scan where available |

## Plans

The assistant gets the same tools on Free and on Pro, and it reads what your account can read on ulsa.ai. What is part of Pro there is part of Pro here: full stories older than 30 days (unless you saved them), and the "why it matters to you" line on a For You story. The plans differ in how much the assistant may ask in a day:

| A day | Free | Pro |
|---|---|---|
| Requests, all tools together | 50 | 600 |
| Searches among them | 15 | 200 |
| Full stories among them | 15 | 300 |
| Pictures (AI Pulse, share cards) | 10 | 60 |
| Assistants connected at once | 2 | 20 |

These are the limits as of December 2026; `get_my_profile` returns the current ones as `daily_limits`. When the day's allowance is used up the assistant is told so, and when it starts again (midnight UTC). Plans are described at [ulsa.ai/plans](https://ulsa.ai/plans).

## Your data

- **What reaches Ulsa**: the tool calls your assistant makes (a search query, a story id, a period) and the access token that names your account. Nothing else from your conversation is sent.
- **What the assistant can read**: Ulsa's stories, and from your account your industry, role, followed industries, what you told Ulsa about your work, and your saved stories. It cannot read your email address, your password or your payment details.
- **What Ulsa keeps**: one line per tool call (which tool, when, whether it worked, how much came back) for 90 days, to enforce limits and keep the service running. Search queries and story ids are not stored in it. A search query is turned into numbers (an embedding) by Cohere, so stories can be matched by meaning; Cohere does not receive your email address.
- **What changes**: nothing. There is no tool that writes.

Ulsa's privacy policy: [ulsa.ai/privacy](https://ulsa.ai/privacy). Terms: [ulsa.ai/terms](https://ulsa.ai/terms).

Your assistant's own provider also handles what you type and what the tools return, under its own terms.

## Support

[ulsa.ai/contact](https://ulsa.ai/contact) or support@ulsa.ai.

## Developing

No build step and no dependencies beyond Python 3.10 or newer.

```text
python scripts/validate.py           # check every manifest and skill
python scripts/make_assets.py        # redraw assets/ from the logo's pixel grid
python scripts/build_openai_zip.py   # dist/ulsa-<version>.zip for the ChatGPT plugin portal
```

`validate.py` runs on every push (`.github/workflows/validate.yml`). When you change the version, change it in every manifest; the check fails if they disagree. `claude/skills` is a copy of `skills/`: change both, the check fails if they differ.

## Licence

The contents of this repository are under the [MIT licence](LICENSE). The licence does not cover the Ulsa service, its stories, or the Ulsa name and logo.
