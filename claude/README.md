# Ulsa for Claude

[Ulsa](https://ulsa.ai) turns each day's AI news into short, sourced stories for professionals, sorted by industry and role. This plugin connects Claude to your Ulsa account, so you can ask what changed in AI for your work and get answers built on those stories, with links.

It is read-only. Claude can search and read, and cannot change anything in your account.

## What you can ask

- What changed in AI for marketing this week, and what should I do on Monday?
- Find me a tool for reading contracts and tell me if it is safe to install.
- I have a client call tomorrow about AI in recruiting. What should I know?

## What is in the plugin

- **The Ulsa server.** Ulsa's hosted MCP server at https://mcp.ulsa.ai/mcp. Nothing runs on your machine.
- **Three skills.** AI news briefing, find an AI tool, and meeting prep. They tell Claude how to use the server for those three jobs.

## Connecting

You need an Ulsa account, Free or Pro. The first time Claude calls Ulsa, your browser opens ulsa.ai, where you sign in and allow the connection. You can end a connection at any time at [ulsa.ai/mcp](https://ulsa.ai/mcp), under Connected agents.

A daily limit of requests applies, set by your Ulsa plan. When it is used up, Claude is told so and when it starts again (midnight UTC). Plans are described at [ulsa.ai/plans](https://ulsa.ai/plans).

## Your data

- **What reaches Ulsa:** the tool calls Claude makes, such as a search query, a story id or a period, and the sign-in that names your account. Nothing else from your conversation is sent.
- **What Claude can read:** Ulsa's stories, and from your account your industry, role, followed industries, what you told Ulsa about your work, and your saved stories. It cannot read your email address, your password or your payment details.
- **What Ulsa keeps:** one line per tool call (which tool, when, whether it worked, how much came back) for 90 days. Search queries and story ids are not stored in it. A search query is turned into numbers (an embedding) by Cohere, so stories can be matched by meaning. Cohere does not receive your email address.

Privacy policy: [ulsa.ai/privacy](https://ulsa.ai/privacy). Terms: [ulsa.ai/terms](https://ulsa.ai/terms).

## Support

[ulsa.ai/contact](https://ulsa.ai/contact) or support@ulsa.ai.

## Licence

MIT, see the LICENSE file. The licence does not cover the Ulsa service, its stories, or the Ulsa name and logo.
