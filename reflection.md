# L06 Reflection

## What did I ask the agent?
I asked the agent to build me an MCP server called "gmail-calendar" with six tools: search emails, read an email, create a draft, list events, find free slots and create an event. Then I tested it and connected it to Claude Code. After that I just talked to it in regular sentences: "what do I have tomorrow?", "write a draft and add an event", "find me a free hour for a study group". At the end I sent myself a meeting request from "Dana" and asked the agent to handle it. It found the email, checked my calendar, set up the meeting and wrote a reply draft.

## How did I check that the result was correct?
I didn't just trust what the agent said. I opened Google Calendar and Gmail and checked with my own eyes that the events were there at the right times and that the draft was sitting in Drafts and wasn't sent. Before every action I read the permission prompt to see exactly which tool it wanted to use and with what parameters. Before uploading to GitHub I checked git status to make sure no secret files (like token.json or client_secret) went in, and then I checked the repo itself.

## Which tool did I leave out, and why?
I left out sending emails and deleting events on purpose. Those are actions you can't take back, so I want to be the one who presses the button. I actually tested it: I asked the agent to send the draft and delete an event, and it told me it simply doesn't have a tool for that and that I should do it myself. That's exactly what I wanted.

## L05 vs L06: what changed?
In L05 I had a program that did one fixed thing. If I wanted something new, I had to change the code. In L06 I write one sentence and the agent decides on its own which tools to use and in what order. In the meeting task it made 7 calls by itself. It also checks first that I'm actually free before booking something, which the L05 program never did.

## Things that surprised me along the way
- Last week's permissions only let the agent create drafts and events, not read emails, so I had to log in again and approve read access.
- The agent was in "auto mode" and did things without asking me. I switched it to manual so I could see and approve each step.
- My files weren't where the slides expected, so I created a private folder (C:\my-private) and pointed the program to it.
