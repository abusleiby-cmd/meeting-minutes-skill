# Worked examples

Two fictional meetings, each with the raw transcript and the minutes the skill produced from it. Names and organisations are invented.

## 1. Formal minutes: a university research committee

- **Transcript:** `research-committee-2026-11-12.vtt` (Microsoft Teams format, `<v Name>` speaker tags)
- **Minutes:** `research-committee-2026-11-12-minutes.md`
- **Prompt used:**
  > Formal minutes please. Research Committee, Example University, Thursday 12 November 2026, 10:00, Microsoft Teams. Members: Prof. Rania Haddad (Chair), Dr Omar Khalil, Dr Karim Odeh, Dr Hana Jaber, Dr Yousef Amr, Prof. Samir Toma, Dr Nour Khoury. In attendance: Dr Lina Nasser (Research Office, Secretary), Ms Maya Saleh (Finance).

What it exercises:
- A room-system speaker label ("Conference Room 2") mapped to a person from her self-introduction
- A member who attended but never spoke (Dr Jaber), and members absent with no apology recorded
- A declaration of interest, with the member leaving and rejoining for one item
- A speech-recognition slip in the resolution ("fifteen thousand" against "fifty thousand" everywhere else)
- A suggestion (ring-fencing for early-career researchers) that was *not* decided and is not recorded as a decision
- An "off the record" remark and small talk, both left out
- "Noted" and "recommended to Council" kept distinct from "resolved"
- Relative dates ("next Monday", "end of this week") turned into calendar dates

Points to confirm returned to the user alongside these minutes:
- [00:06:20] The chair's summary of the resolution was transcribed as "fifteen thousand", but the paper, the presentation and Finance all say fifty thousand (about ten projects at $5,000). The minutes record $50,000.
- [00:06:34] The telephone participant who asked about postdoc eligibility was never identified.
- Prof. Toma and Dr Khoury are recorded as absent; no apologies were mentioned in the meeting.
- The paper references (RC/26/14, RC/26/15) were transcribed from speech, so the official format should be checked.
- The closing time (about 10:12) is estimated from the length of the recording.
- Counting book chapters in next year's report was agreed in principle, but no owner or action was set.

## 2. Standard minutes: a project team sync

- **Transcript:** `website-relaunch-sync-2026-12-07.vtt` (Zoom format, `Name: text` prefixes)
- **Minutes:** `website-relaunch-sync-2026-12-07-minutes.md`
- **Prompt used:**
  > Here's the transcript of our website relaunch sync from Monday 7 December 2026. Can you write up the minutes?

What it exercises:
- A device label ("iPhone") mapped to "Tariq" from his self-introduction, with no surname available
- An obvious transcription error corrected from context ("see a mess" → CMS)
- A task nobody took on ("someone needs to update the privacy page"), recorded with owner `[to confirm]`
- A deferred question (archiving old news) kept as an open item, not a decision
- "By Wednesday" and "end of next week" turned into 9 and 18 December 2026

Points to confirm returned to the user:
- The meeting start time and Tariq's surname were not in the transcript.
- [00:02:39] The privacy-page update has no owner.
- [00:01:47] "see a mess" was read as "CMS".
- [00:00:13] "iPhone" was identified as Tariq from his introduction.
