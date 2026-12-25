# Fluent Voice

Learn to **speak** French for everyday life in France, with Claude. Fluent Voice
asks where you are and where you need to be, plans the route between them, and
then gets you talking: at the market, on the phone to a landlord, at a friend's
dinner table.

It is a plugin for Claude, free and open source.

> **Built on [Fluent](https://github.com/m98/fluent) by Mohammad Kermani and
> contributors** (MIT). Fluent's spaced repetition, mistake log, progress
> tracking and safe saving are the engine underneath. If you want typed practice
> in any language, use the original. See [CREDITS.md](CREDITS.md).

**Status: 0.1, early.** The scripts and the sound lab are tested. The lessons have
not yet been reviewed by a French teacher or tried by a group of learners. See
[what we do not know yet](#what-we-do-not-know-yet).

## Install

You need Claude Code (in the terminal, or the Code tab of the Claude desktop app)
and Python 3.8 or newer. Type this in a session:

```
/plugin install fluent-voice --marketplace jaydeshpande/fluent-voice
```

Or from a terminal:

```bash
claude plugin marketplace add jaydeshpande/fluent-voice
claude plugin install fluent-voice@fluent-voice-marketplace
```

**In the Claude app (chat, Cowork, phone):** open Plugins, choose Add, then Add
marketplace, and enter `jaydeshpande/fluent-voice`. Chat can hold conversations
but cannot save progress by itself, so use the summary described
[below](#talking-on-your-phone).

## Start

```
/fluent-setup
```

Tell it your level in your own words ("A2 but rusty" is fine), your target, and how
much time you have. It checks your estimate with a short spoken test and shows
whether the date is realistic. Then, each day:

```
/fluent-learn
```

You can also just say what you want: "let's practise ordering in a café".

| Command | What it does |
| --- | --- |
| `/fluent-setup` | Current level, target level, time, plan |
| `/fluent-learn` | Today's session, chosen for you |
| `/fluent-voice` | Spoken conversation or role-play, corrections at the end |
| `/fluent-sounds` | Hear and say difficult sounds in the sound lab |
| `/fluent-video` | Watch a short clip, imitate it, retell it |
| `/fluent-monologue` | Tell one story in 4, 3, then 2 minutes |
| `/fluent-oral-check` | Mock oral exam, compared with last time |
| `/fluent-review` | Reviews due today, answered aloud |
| `/fluent-vocab`, `/fluent-reading`, `/fluent-writing`, `/fluent-speaking` | Words, reading, writing, typed chat |
| `/fluent-progress` | Where you are on the route |
| `/fluent-import` | Bring in a session from your phone |

If another plugin has a command with the same name, type the full form, such as
`/fluent-voice:fluent-learn`.

## How long it takes

| From | To A2 | To B1 | To B2 |
| --- | --- | --- | --- |
| Zero | 260 h | 410 h | 610 h |
| A1 | 140 h | 290 h | 490 h |
| Between A1 and A2 | 70 h | 220 h | 420 h |
| A2 | | 150 h | 350 h |
| B1 | | | 200 h |

These are one Alliance Française's classroom hours. Learning alone may take longer.
Levels C1 and C2 are [planned](packs/fr-FR/ROADMAP-C1-C2.md).

## Talking

**On your computer.** Start a voice call in the Code tab, if your account has it, or
use dictation. Then say "let's talk in French". Your session saves itself.

### Talking on your phone

1. In the Claude app's voice settings, set the language to French, not automatic.
2. Say "let's practise French, I'm at A2, be the pharmacist".
3. Say **« on fait le bilan »** to finish. Claude gives you three fixes and writes a
   short summary.
4. Later, paste that summary into Claude on your computer: "import this session".

## The sound lab

A page that opens in your browser and runs only on your computer.

- **Listen:** which word was it, *rue* or *roue*? Recordings come from
  [Lingua Libre](https://lingualibre.org) speakers.
- **Say:** record yourself and compare with a model.
- **Talk:** timed talks, with a count of long pauses.
- **Video:** a clip, the five steps, and a place for your phrases.

It does not grade your pronunciation. Claude works from a transcript and cannot
hear you, and no free scorer we found has been shown to work on learners' French.
You compare by ear, and a teacher once a month is the best check there is.

## Your data

Progress is stored in `~/.claude/fluent-voice-data/`, one folder per language, and
survives updates. Recordings stay in the browser tab and vanish when you close it.
Details: [PRIVACY.md](PRIVACY.md).

What the plugin runs: small Python scripts, using only the standard library, plus
hooks that back up your progress, check it is valid, and stop answers from being
shown too early. The hooks do nothing until you have run setup.
What it contacts: Wikimedia Commons for recordings, and YouTube if you play a clip.

## What we do not know yet

- Whether an installed skill behaves well in **phone** voice mode. Anthropic's help
  pages do not say.
- How often speech recognition **silently corrects** a learner's mistakes.
- Whether the twelve starter clips suit their levels. They were found by search and
  no teacher has checked them.
- Whether all the listed Lingua Libre speakers grew up in France.

If you can help with any of these, [open an issue](https://github.com/jaydeshpande/fluent-voice/issues).

## Other languages

French sits in a [language pack](docs/ADDING-A-LANGUAGE.md). Everything else is
shared, so Spanish or another language needs a new folder, not a new plugin. A
two-sound Spanish pack is included only to test this.

## Development

```bash
python -m unittest discover -s tests
python scripts/pack.py check
claude plugin validate --strict .
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Licence: [MIT](LICENSE). The common-word
list is CC BY-SA 4.0, see [CREDITS.md](CREDITS.md).
