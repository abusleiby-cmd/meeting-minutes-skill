# Minutes templates

Three templates: **Standard** (the default), **Formal** (governing bodies) and **Brief** (stand-ups and quick syncs). If the user supplies their organisation's own template, use theirs instead and map the content onto it.

Square-bracketed text is guidance. Replace it, and delete any line that doesn't apply rather than leaving it empty. The exception is a line that matters but is unknown, such as the date or the chair: keep it and write `[to confirm]`.

Contents:
1. Standard minutes
2. Formal minutes
3. Brief minutes
4. Shared conventions (action IDs, dates, names, drafts)

---

## 1. Standard minutes

```markdown
# [Meeting title] — Minutes

**Date:** [Weekday DD Month YYYY]
**Time:** [start–end, time zone]
**Location / platform:** [room, or Zoom / Teams / Google Meet]
**Chair:** [name]
**Minutes:** [name of minute-taker, or "Prepared from the meeting transcript"]

**Present:** [Name (role), Name (role), …]
**Apologies:** [names, if mentioned]
**Also attending:** [guests or presenters]

## Summary
[Three to five sentences covering the purpose of the meeting and its main outcomes. A reader who stops here should know what was decided.]

## 1. [Agenda item or topic title]
[One or two short paragraphs, or three to six bullets, on the substance: what was presented, the options considered, the main concerns and figures, and why the meeting landed where it did.]

**Decided:** [decision in one sentence; several decisions as bullets] *(or: No decision; continued at the next meeting)*
**Actions:** A1, A2

## 2. [Agenda item or topic title]
…

## Action items
| # | Action | Owner | Due |
|---|--------|-------|-----|
| A1 | [verb-first task, specific enough to act on] | [name] | [DD Mon YYYY / Not set] |
| A2 | … | [to confirm] | … |

## Open questions and parked items
- [question or deferred item, with who is expected to bring it back, if said]

## Next meeting
[Date, time and place if agreed; otherwise "To be confirmed".]
```

Notes:
- With more than about five decisions, add a **Decision log** table (`# | Decision | Item`) before the action items so readers can scan them.
- Write actions verb-first: "Circulate the revised budget to all members", not "Budget".
- Each action appears once in the table, with its ID referenced under its item.

---

## 2. Formal minutes

For boards, trustees, councils, senates, statutory or academic committees and AGMs. Minute items are numbered; the organisation may use a running reference such as `RC/2026/41`. If earlier minutes show one, continue it; otherwise use simple numbers.

```markdown
**[ORGANISATION NAME]**
**[Name of body, e.g. Research Committee]**

# Minutes of the [ordinary / extraordinary] meeting
held on [Weekday DD Month YYYY] at [time], [location / online via platform]

*DRAFT — subject to approval at the next meeting*

**Present:** [Name (Chair)], [Name], [Name], …
**In attendance:** [Name (Secretary)], [Name (role, for item X)]
**Apologies:** [names]
**Absent:** [names, if the attendee list shows them and no apology was given]

---

### 1. Opening and welcome
1.1 The Chair opened the meeting at [time] and welcomed members[, in particular new member …].

### 2. Quorum
2.1 The meeting was quorate. *(or: Quorum [to confirm]: not stated in the meeting)*

### 3. Declarations of interest
3.1 No declarations of interest were made.
*(or: [Name] declared an interest in item [n] ([nature]) and did not take part in the discussion or decision on that item.)*

### 4. Minutes of the previous meeting
4.1 **RESOLVED:** That the minutes of the meeting held on [date] be approved as a correct record[, subject to the following amendment: …].

### 5. Matters arising and review of actions
5.1 [Action from previous meeting]: [status as reported: completed / in progress / carried forward].

### 6. [Substantive item title] *(Paper [ref], presented by [name])*
6.1 [Name] presented [the paper / an update on …]. [One or two sentences on what was put to the meeting.]
6.2 In discussion, members noted [main points, neutral and concise; attribute only proposals, dissent and expert input].
6.3 **RESOLVED:** That [exact substance of the decision].
    Proposed: [name]; Seconded: [name]. [For [n], Against [n], Abstentions [n] / Carried unanimously / Agreed by consensus]
6.4 **ACTION:** [task] — [owner] — [due date]

*(Use the verb the meeting used: **RESOLVED** / **APPROVED** for decisions within its authority; **RECOMMENDED** to [higher body] when it is recommending; **NOTED** or **RECEIVED** for reports taken for information; **ENDORSED** where it supports something another body decides.)*

### 7. Any other business
7.1 [item] *(or: There was no other business.)*

### 8. Date of next meeting
8.1 The next meeting will be held on [date, time, place] *(or: [to confirm])*.

The meeting closed at [time].

---

**Action log**

| Ref | Action | Owner | Due | Minute |
|-----|--------|-------|-----|--------|
| A1 | … | … | … | 6.4 |

Signed: ______________________ (Chair)    Date: ______________
```

Notes:
- Record a member's dissent by name only if they asked for it to be recorded, or the vote was recorded by name.
- Items taken in closed session: "Item [n] was discussed in closed session." Then the resolution, if one was made public. Nothing more unless the user says otherwise.
- If a member leaves or arrives mid-meeting, note it at the item where it happens ("Dr X left the meeting"), especially if it affects the quorum.
- Keep the formal skeleton (opening, quorum, declarations, previous minutes, AOB, next meeting) even when an item was brief. If a standard item didn't happen in the transcript, mark it `[to confirm]` rather than inventing it ("No declarations were made" is a statement of fact, so only write it if the chair asked and no one declared).

---

## 3. Brief minutes

```markdown
# [Team / meeting name] — [DD Mon YYYY]

**Attendees:** [names]

**Decisions**
- [decision]

**Actions**
| Owner | Action | Due |
|-------|--------|-----|
| [name] | [task] | [date / Not set] |

**Updates** *(only if useful)*
- [name]: [one line]

**Blockers and risks**
- [blocker], [who is unblocking it]

**Next check-in:** [date or "Usual time"]
```

---

## 4. Shared conventions

- **Action IDs:** A1, A2, … in order of first appearance. Formal minutes may use the minute number instead.
- **Dates:** "Friday 18 December 2026" in text and "18 Dec 2026" in tables. Use one style throughout, following the user's locale if known. Write time zones when attendees are in more than one.
- **Names:** full name and title at first mention in the attendance list; after that, the form the organisation uses (e.g. "Dr Haddad" in formal minutes, first names in an informal team).
- **Unknowns:** `[to confirm]` inline. Never leave a blank cell, which looks like an oversight; write "Not set" or `[to confirm]`.
- **Draft status:** formal minutes stay marked DRAFT until approved. Standard minutes don't need the label unless the user's organisation uses it.
