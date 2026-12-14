---
name: meeting-minutes
description: Turn a meeting transcript into accurate, well-structured meeting minutes with attendance, discussion summaries, decisions and action items (owner and due date). Use whenever the user shares or points to a meeting transcript — Zoom, Microsoft Teams, Google Meet, Otter, Fireflies, Whisper, a .vtt, .srt, .docx, .json or pasted text — and wants minutes, MoM, meeting notes, a summary, decisions or action items from it, including board, council and committee meetings that need formal minutes. Also use for requests like "write up this meeting" or "what did we agree on?" about a transcript, even if the word "minutes" never appears.
---

# Meeting minutes from transcripts

Minutes are the record of what a meeting decided and who committed to do what. People act on them, and for boards, councils and committees they can carry governance, legal or audit weight. Two things matter most:

- **Fidelity.** Nothing goes into the minutes that the meeting did not say. A wrong owner, an invented deadline or a "decision" that was only a suggestion does real damage once the minutes are circulated.
- **Usefulness.** A reader should find the decisions and their own actions in seconds.

A transcript is noisy, verbatim and chronological. Minutes are short, neutral and organised by topic. The work is translating one into the other, not summarising every line.

## Inputs

- **Required:** the transcript (file or pasted text).
- **Use if provided:** agenda, attendee list with roles, meeting title/date/time/place, the chair and minute-taker, previous minutes or an open action log, the organisation's own minutes template.

If the user supplies their own template, follow it in place of the built-in ones. Don't stop to ask for missing context: draft from what you have, mark each gap inline as `[to confirm]`, and list the gaps for the user at the end (see Step 6). The exception is a file that clearly contains two or more separate meetings: ask which one to minute, or minute each separately.

## Step 1 — Get clean text

Caption files split speech into 2–5 second fragments and repeat the speaker on every line, which makes topics hard to follow and wastes context. Normalise them first:

```bash
python scripts/clean_transcript.py <transcript-file> --stats -o clean.txt
```

(`scripts/` is inside this skill's folder.) It handles `.vtt`, `.srt`, `.docx` (Teams/Otter exports), `.json` (Whisper, AssemblyAI, Fireflies-style) and `.txt`, merges fragments into speaker turns like `[00:12:05] Sara Haddad: …`, and prints duration, speakers and each speaker's share of the talk. Add `--strip-fillers` to drop "um/uh". If you can't run code, read the file directly and do the same merging mentally.

Pasted text that is already readable can be used as is.

**Long transcripts** (roughly more than 25,000 words, or more than two hours): work through them in segments and keep a running extraction table (format in `references/extraction-guide.md`) so items from early in the meeting are not lost or overwritten by later ones.

## Step 2 — Orient before writing

Establish four things first; getting them wrong spoils everything downstream.

1. **Who is speaking.** Labels are often `Speaker 2`, a device name ("Conference Room B", "iPhone") or a nickname. Map them to real names using self-introductions, the chair addressing people ("Thanks, Omar"), the attendee list, and roles mentioned. If you can't map a label with confidence, keep it as `Speaker 2 (unidentified)` and flag it. Never guess a name.
2. **Who attended.** Speakers are not the same as attendees, since silent participants leave no trace. Use the attendee list if given; otherwise title the list "Participants identified from the transcript".
3. **The structure.** Use the agenda if given. Otherwise derive the topics from the chair's transitions ("next item", "moving on to", "item 4") and from shifts in subject. Note the timestamp range of each topic.
4. **The date.** Take it from the user, the file name or the transcript. You need it to turn "by Friday" into a real date.

## Step 3 — Extract

For each topic, pull out four kinds of content. Note the timestamp of every decision and action as you go; you'll need it in Step 5, and it lets the user check you.

- **Discussion points:** the substance, such as options considered, concerns raised, figures quoted and the reasoning that led to the outcome.
- **Decisions:** only what the meeting actually agreed. Signs include an explicit "agreed", "approved" or "let's go with X" that nobody contests, a chair's summary that is accepted, or a vote result. Suggestions, preferences and "we should probably…" are not decisions; record them as discussion or as open questions. This distinction is the most common source of error, so `references/extraction-guide.md` lists cue phrases on both sides.
- **Action items:** task + owner + due date.
  - The owner must be named or must clearly accept ("I'll take that"). If no one is named, write `Owner: [to confirm]`. Group tasks ("everyone to review the draft") go to the group, e.g. "All members".
  - Turn relative dates into absolute ones using the meeting date: "by Friday" said on Monday 14 December 2026 becomes Friday 18 December 2026. Keep vague timings as said ("before the next meeting", "ASAP"). If no timing was given, write "Not set". Don't invent one.
- **Open questions and parked items:** things raised but not resolved, deferred to a later meeting, or waiting on information.

## Step 4 — Choose the style and draft

Read `references/templates.md` before drafting. Three styles:

| Style | Use for | Signals in the transcript |
|---|---|---|
| **Formal** | Boards, trustees, councils, senates, statutory or academic committees, AGMs | Motions, "proposed/seconded", votes, quorum, "resolved", declarations of interest, approval of previous minutes |
| **Standard** (default) | Team, project, management, department and client meetings | Agenda or clear topics, decisions and tasks, no formal procedure |
| **Brief** | Stand-ups, quick syncs, meetings under ~20 minutes, or "just give me the actions" | Status updates, blockers, short |

If the user names a style, use it. Otherwise infer it and say in one line which you chose, so they can ask for another.

Writing rules:

- **Organise by agenda item or topic, not by clock.** Merge a subject that came up three times into one item.
- **Neutral, past tense, reported speech:** "The committee discussed…", "Dr Haddad noted that…". Minutes record; they don't praise, judge or editorialise.
- **Attribute by name only when it matters:** a proposal, a dissent, an expert input, a presenter, or who moved and seconded in formal minutes. Otherwise attribute to the group. Naming everyone turns minutes back into a transcript and can expose people for thinking aloud.
- **Summarise, don't transcribe.** As a rough guide, one page of standard minutes per hour of meeting. Formal minutes give resolutions in full and discussion briefly. Quote verbatim only for the exact wording of a resolution or when the user asks.
- **Keep facts exact:** amounts, dates, percentages, names of documents, systems and organisations. These are what readers check.
- **Leave out** small talk, technical difficulties ("can you hear me?"), jokes, side conversations, anything said "off the record", and personal matters such as health or family, unless they bear on the business (e.g. a member's apology for absence).
- **Confidential or closed-session items:** record only that the item was discussed in closed session, plus any resolution, unless the user says otherwise.
- **Language:** write in the language the user asks for; by default, the language of the user's request. Translate mixed-language transcripts into that one language, keeping names, official titles and document names as they appear in the source and spelling each name the same way throughout.

## Step 5 — Verify before delivering

Check the draft against the transcript (or your extraction notes with timestamps):

1. **Each decision** traces to a moment where the meeting actually agreed. If you can't point to one, downgrade it to discussion or mark it `[to confirm]`.
2. **Each action** has a task, an owner and a due date, or the gap is visible (`[to confirm]` / "Not set").
3. **Nothing is invented:** no attendee, date, figure, owner or vote count that isn't in the inputs.
4. **Names** are spelled consistently and the speaker mapping holds up across the whole meeting.
5. **Numbers** match the transcript. Speech recognition often garbles figures ("fifteen"/"fifty", "thirteen"/"thirty"); if context leaves doubt, flag it.
6. **Coverage:** every topic in your Step 2 list appears in the minutes.

## Step 6 — Deliver

- **The minutes**, in the format the user asked for: a Word document, PDF or Google Doc, using whatever document tools or skills the environment provides, or Markdown. Without any instruction, write a Markdown file named `minutes-YYYY-MM-DD-<short-title>.md`, or put the minutes in the reply if you can't create files. Formal minutes carry "DRAFT — subject to approval" until the body approves them.
- **Points to confirm**, in your reply rather than inside the minutes: unidentified speakers, decisions you weren't sure of, missing owners or dates, garbled figures and inaudible passages, each with its timestamp. Keeping these out of the document lets the user circulate the minutes once they've resolved them. The inline `[to confirm]` markers make sure nothing unresolved slips through unnoticed.
- Offer, but don't produce unasked, a short follow-up email to attendees listing the decisions and their actions.

## Situations to handle

- **No agenda, rambling discussion:** cluster by subject and give each cluster a plain title.
- **Partial recording** (starts mid-discussion or cuts off): minute what is there and add a one-line note at the top of the minutes saying the record is incomplete.
- **Notes plus transcript:** use both. Where the chair's or secretary's notes conflict with the transcript, flag the conflict rather than silently picking one.
- **Previous action log provided:** add "Review of previous actions" with the status of each item as reported in the meeting; items not mentioned are "Not discussed".
- **Poor transcription quality:** still draft, but flag heavily. Don't smooth over passages you couldn't understand.
- **Recommendations to a higher body:** many committees "recommend to Council" rather than "approve". Keep the verb the meeting used, because it determines who has actually decided (see the formal-minutes section of the extraction guide).

## Files in this skill

- `scripts/clean_transcript.py` — normalises transcript files into speaker turns, with stats. Standard library only.
- `references/templates.md` — the formal, standard and brief templates. Read before drafting.
- `references/extraction-guide.md` — decision and action cue phrases, date rules, speaker identification, speech-recognition pitfalls, formal-minutes conventions and the long-transcript extraction table. Read when the meeting is formal, long or ambiguous.
- `examples/` — two sample transcripts with the minutes produced from them (one formal, one standard). Look at one to calibrate length and tone.
