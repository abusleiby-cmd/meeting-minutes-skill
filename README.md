# Meeting Minutes — a Claude skill

Turn a meeting transcript into accurate, well-structured minutes: attendance, a short summary, discussion by agenda item, decisions, and an action table with owners and due dates.

The skill is built for minutes people will actually circulate and act on. Its main rule is that nothing goes into the minutes that the meeting didn't say. Suggestions aren't promoted to decisions, owners and deadlines aren't invented, and anything uncertain (an unidentified speaker, a garbled figure, an action nobody took on) is marked `[to confirm]` and listed for you to check before you send the minutes out.

## What it does

- **Reads the usual transcript formats:** Zoom, Microsoft Teams, Google Meet, Otter, Fireflies and Whisper exports, as `.vtt`, `.srt`, `.docx`, `.json` or plain text, or text pasted into the chat. A bundled script merges caption fragments into clean speaker turns.
- **Picks the right style** and tells you which one it used:
  - **Formal** for boards, councils, senates and committees: numbered minutes, quorum, declarations of interest, resolutions with proposer and seconder, votes, an action log and a signature block
  - **Standard** for team, project and management meetings: summary, items, decisions and an action table
  - **Brief** for stand-ups and quick syncs: decisions, actions and blockers
- **Separates decisions from discussion**, using cue phrases and tests for real agreement.
- **Turns relative dates into calendar dates** ("by Friday" becomes Friday 18 December 2026) using the meeting date.
- **Maps speaker labels to people** ("Speaker 2", "Conference Room B", "iPhone") from introductions and context, and flags any it can't place.
- **Leaves out** small talk, technical trouble, off-the-record remarks and personal matters.
- **Gives you a "points to confirm" list** with timestamps, kept separate from the minutes so the document stays clean.
- **Writes in your language:** mixed-language meetings are minuted in one language, with names spelled consistently.

You can also give it an agenda, an attendee list, previous minutes or your organisation's own minutes template. It uses them when present and doesn't stop to ask when they're missing.

## Install

### In the Claude apps (web, desktop)

1. Download `meeting-minutes.zip` from this repository's [Releases](../../releases) page, or make it yourself: zip the `meeting-minutes` folder, so that the archive contains `meeting-minutes/SKILL.md` and not `SKILL.md` on its own. (GitHub's green "Code → Download ZIP" button adds an extra folder level, so it won't work as-is.)
2. Make sure code execution and file creation are turned on in Claude's settings.
3. Go to **Customize → Skills**, click **+**, choose **Create skill → Upload a skill**, and select the zip.

On Team and Enterprise plans, an owner may first need to enable skills for the organisation. See Anthropic's help article [Use skills in Claude](https://support.claude.com/en/articles/12512180).

### In Claude Code

Copy the skill folder into your personal skills directory (available in all your projects):

```bash
git clone https://github.com/YOUR-USERNAME/meeting-minutes-skill.git
mkdir -p ~/.claude/skills
cp -r meeting-minutes-skill/meeting-minutes ~/.claude/skills/
```

To use it only in one project, copy it into that project's `.claude/skills/` folder instead. See the [Claude Code skills documentation](https://code.claude.com/docs/en/skills).

The skill follows the open [Agent Skills](https://agentskills.io) format, so other tools that support that format can load it too.

## Use

Attach or paste a transcript and ask in your own words. For example:

- "Write up minutes from this Teams transcript."
- "Formal minutes please. This is the Board of Trustees meeting of 3 March 2026; attendee list below."
- "What did we decide in this call, and who's doing what?"
- "Just the action items from this stand-up."
- "Minutes in Arabic, please. The transcript is mixed Arabic and English."

You get the minutes as a document (Markdown by default, or Word or PDF if you ask and your environment supports it), plus a short list of points to confirm.

Minutes produced from a recording are a draft. Read them, resolve the points to confirm, and have the chair or the meeting approve them before treating them as the official record.

## The transcript cleaner

`meeting-minutes/scripts/clean_transcript.py` also works on its own. It uses only Python's standard library (Python 3.8 or newer):

```bash
python meeting-minutes/scripts/clean_transcript.py meeting.vtt --stats -o clean.txt
```

```
[00:03:21] Rania Haddad: Fine, we'll carry that forward. Item five, the internal research grants call...
[00:03:55] Lina Nasser: Thank you. So, the paper proposes that we run the internal call again next year...
```

`--stats` prints the recording span, the word count and each speaker's share of the talk, and flags generic or device labels. Other options are `--no-timestamps` and `--strip-fillers` (removes "um", "uh" and "erm").

## Repository layout

```
meeting-minutes-skill/
├── README.md
├── LICENSE
└── meeting-minutes/                   ← the skill (this folder is what you install)
    ├── SKILL.md                       ← workflow and rules Claude follows
    ├── references/
    │   ├── templates.md               ← formal, standard and brief templates
    │   └── extraction-guide.md        ← decisions vs. suggestions, owners, dates,
    │                                     speaker mapping, transcription pitfalls
    ├── scripts/
    │   └── clean_transcript.py        ← transcript normaliser
    └── examples/                      ← two sample transcripts with their minutes
```

## Customising

- **House style:** edit `references/templates.md`, or simply give Claude your organisation's template when you ask. A supplied template always takes priority.
- **Default style or language:** change the relevant lines in `SKILL.md` (Step 4).
- **Your organisation's conventions** (minute numbering such as `BOT/2026/41`, or approval wording) can go in the formal template.

## Privacy

Transcripts often contain personal and confidential information. The skill leaves out off-the-record remarks and personal matters, but you remain responsible for what you circulate, and for following your organisation's rules on recording meetings and processing transcripts.

## License

MIT. See [LICENSE](LICENSE).
