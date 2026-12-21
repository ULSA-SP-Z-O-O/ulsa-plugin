---
name: meeting-prep
description: Prepare the user for a meeting, client call, pitch or interview about AI in a given industry or on a given AI topic, using Ulsa's recent stories - what happened, what to say, what to ask. Use when the user mentions an upcoming call, meeting, presentation or interview and wants to know what is going on in AI for a field such as recruiting, law, healthcare or finance.
---

# Meeting prep

Give the user a brief they can read in two minutes before the call, built from Ulsa's stories.

## Steps

1. Work out the industry and the topic from the request ("AI in recruiting"). If the industry is unclear, ask one short question before calling anything.
2. Call `get_pulse` with `include_image: false` and no industry to get the industry codes, then `get_pulse` with that industry (again without the picture, unless the user wants it) for how much is changing there and which stories drive it.
3. Call `get_feed` with `scope` set to the industry code, `period: "last-7-days"` and `sort: "top"` for the week's biggest stories.
4. If the request names a topic, a company or a regulation, call `search` for it too, with `industries` set to the code and `since` set to about a month back.
5. Call `fetch` for the two or three stories the brief will lean on, for their numbers, quotes and sources.
6. Call `get_my_profile` if the user's own role should shape the angle (seller, advisor, candidate).

## The brief

Keep it to one screen:

- **The situation**, in two sentences: what is moving in AI for this industry right now.
- **Three to five things to know**, one line each, with the date and the story's page on Ulsa.
- **Talking points**: what the user can say, each resting on a story.
- **Questions to ask** the other side: two or three that show the user is current.
- **Watch out**: anything contested, unconfirmed or a day old that the user should not overstate.

Numbers, dates and quotes come from the stories; mark anything else as your own reading. If a story would work well on a slide or in a message, `get_share_card` gives its picture. `get_pulse` and `get_share_card` return a picture: show it where the chat can show images; otherwise give the reader the picture from the result.

## Daily limits

Every reader has a daily allowance of requests, set by their Ulsa plan (`plan` and `daily_limits` in `get_my_profile`). A refusal with the code `mcp.rate_limited` means it is used up: tell the reader when it starts again, answer from what you already have, and do not turn it into a pitch.
