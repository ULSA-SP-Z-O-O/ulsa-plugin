---
name: find-ai-tool
description: Find a skill, MCP server, plugin or other add-on for an AI assistant in Ulsa's reviewed Skills catalog, and report what is known about whether it is safe to install - security scan where available, licence, cost, setup effort, upkeep. Use when the user asks for a tool, skill, plugin, MCP server or add-on for a task, asks what to add to their assistant, or asks whether an AI tool is safe to install.
---

# Find an AI tool and check it

Recommend add-ons from Ulsa's Skills catalog and say plainly what is known about each. The catalog lists third-party software. Recommend; never install.

## Steps

1. Call `search_skills` with the task in the user's own words ("read contracts and flag risky clauses"). Pass `type` only if they asked for one kind: `skill`, `mcp`, `plugin` or `other`.
2. If the search finds little, browse with `list_skills`: narrow by `category`, `industry` (a code; `get_pulse` with `include_image: false` and no industry lists them), `cost` (`free`, `account`, `limit`, `paid`) or `setup` (`no_code`, `low_code`, `developer`).
3. Call `get_skill` for the two or three candidates that fit the task most closely. Do not recommend an add-on from its card alone.

## What to report for each

- What it does, and how well it fits the task the user described.
- Cost (`cost`, `cost_note`) and how hard it is to set up (`setup`).
- Licence (`license`).
- The security scan where available: its result, the scanner, and the risk score when there is one. Not every entry has a scan; when one has none, say so. A scan is evidence, not a guarantee. Say that.
- Upkeep: when it last changed (`updated`), its stars, its quality score.
- How to add it: the install command when the catalog has one, and the link (`url`).

## Is it safe to install?

Answer the question the user asked, from what the catalog knows:

- State what was checked (the scan, when there is one) and what was not (nobody at Ulsa or here has audited the code).
- Name what the add-on would be able to reach once installed: files, accounts, the network. Use the catalog's description; if it does not say, say that it does not.
- Prefer the candidate with a clean scan, a clear licence and recent upkeep, and say why.
- If nothing in the catalog fits, say so. Do not invent a tool or recommend one from memory as if it were in the catalog.

Do not run an install command or add the tool yourself unless the user asks you to after reading your answer.
