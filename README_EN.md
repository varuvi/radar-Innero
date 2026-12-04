# radar-Innero · Your professional identity and your LinkedIn pipeline

**English** | [Español](README.md)

A plugin for **ChatGPT** and **Claude** that turns your **Innero Impacto report** (the RADAR method by Arancha Ruiz Bachs) into an assistant that writes like you, advises you honestly, keeps your files up to date and moves your LinkedIn from news to post, always with your approval.

Everything lives in text files on your computer: they are the only source of truth, and nothing is made up.

## Installation

There are two platforms and, on each one, several ways to install. They all end the same way: a guided setup where the assistant asks for your name, your report and your sectors, step by step and in plain words.

### On ChatGPT

1. **The easiest: the zip and the bootstrap prompt (one step).** On the repo's GitHub page, **Code > Download ZIP**. Open a new ChatGPT chat, attach the zip and paste the contents of `BOOTSTRAP_PROMPT.md`. The assistant runs an installer that sets everything up and checks it in seconds, and only asks your name. If ChatGPT cannot run programs in that chat (it happens on the web version), it says so in one sentence and gives you four manual steps.
2. **As a plugin with @plugin-creator.** In a chat, mention `@plugin-creator` and upload the six skills from `skills/`, each with its `SKILL.md` and its `references/`, so it includes them in a plugin called radar-Innero. Details in `docs/guia-chatgpt.md`.
3. **In Codex (marketplace).** The repo is a marketplace: `codex plugin marketplace add varuvi/radar-Innero`.

Custom GPTs are being retired on December 11, 2026 (OpenAI's official FAQ): the way forward on ChatGPT is plugins with skills, and this repo's skills follow the open SKILL.md format, the same one Claude uses.

### On Claude

You need a paid plan (Pro, Max, Team or Enterprise: skills are not on the free plan) and, on claude.ai, to enable "Code execution and file creation" (Settings > Capabilities).

1. **On claude.ai and Cowork.** Under Customize > Plugins: Add > **Upload plugin** with the repo zip, or Add > **Add marketplace** with the repo's GitHub address (the repo is already a marketplace). The plugin is saved to your account and its skills work in chat, Cowork and Claude Code.
2. **In Claude Code.** To try it: `claude --plugin-dir ./radar-Innero`. For good: copy the folder to `~/.claude/skills/` or add the marketplace with `/plugin marketplace add varuvi/radar-Innero`. When a session opens, the plugin itself starts your configuration site on your computer.
3. **Then, the installer.** Paste the contents of `BOOTSTRAP_PROMPT.md` into a new chat: it installs or updates in one step without touching your data.

The complete guides for each platform are in `docs/guia-chatgpt.md` and `docs/guia-claude.md` (in Spanish).

### How to tell you are on the right version

The top of every page of your site shows "radar-Innero · version …". That number must match the repository's latest release (the first entry in `CHANGELOG.md`). When the site starts or restarts, the assistant also tells you which version is running. If it does not match, you are looking at an old copy: follow the steps below.

### Updating to a new version

1. **Download the new zip.** On the repo's GitHub page: **Code > Download ZIP** (`main` branch).
2. **Run the bootstrap prompt again** (`BOOTSTRAP_PROMPT.md`) with that zip. It detects your existing data, updates without asking anything and without touching it (configuration, voice, achievements and sectors are kept). A reinstall from scratch only happens if you ask for it in those words and confirm twice; save a copy first with "Download my configuration".
3. **Close the old copy and restart the site.** Close the old site's tab. The old copy shuts itself down after 12 hours without use; to close it now, restart the app (Codex, Claude) or the computer. Then restart the site.
4. **Read the final summary.** When it finishes, the assistant runs an automatic check and gives you a summary: the installed version, the version of the running site (restarted so it loads the latest), whether your data is still there and whether the text of your two scheduled tasks is up to date; if it is not, you get the new text ready to paste. It ends with "all correct" or with what is missing, never with an unchecked "done".
5. **Check the version label.** The top must show the new version. If it shows an old one, tell the assistant the old version keeps showing: the new version's startup does not reuse an old site and tells you which is which; if the old one still appears, the folder that starts the site needs fixing (the bootstrap prompt does that).

Your data is only on your computer.

## What it does

| Piece | What for |
|---|---|
| `skills/radar-espejo` | Writes like you: posts, bios, pitches, messages |
| `skills/radar-consejero` | Talks with you from your RADAR and challenges you |
| `skills/radar-actualizar` | Proposes changes when there is new material |
| `skills/radar-linkedin` | Coordinates the LinkedIn pipeline from news to post and learning |
| `skills/radar-linkedin-curador` | Lists the day's news (from all your sectors) and lets you pick by number |
| `skills/radar-linkedin-redactor` | Post and 9-slide carousel in your voice, after four questions per story |
| `sitio/` | Your configuration site: home, settings (name, report, voice, sectors, design), news and pipeline |
| `datos/` | Your files, the only source of truth |
| `diseno/` | The design system, changeable with the address of a site you like |
| `pipeline/` | The scripts (carousels, panel, Metricool), the scheduled tasks and the samples |

The assistant is called **Radar** followed by your first name (for example, Radar Valen). It gets it when the plugin is installed (or asks you on first setup) and you can change it anytime on your configuration site.

## The LinkedIn pipeline

```
daily batch          you pick             writer: article,          you review       publishing         learning
your sectors     →   by number        →   positions, 4 questions    and approve   →   Metricool or    →  record and criteria
(ones you add)       (1 to 3, max 5)      post + 9-slide carousel                   manual             improvement
```

- Two mandatory stops: **you pick the news** and **you approve the draft**. Nothing is published or scheduled without your explicit OK.
- The voice comes from your files: your rejections with their strength, your mechanics, your priorities. Figures not found in your files carry `[verify figure]`.
- Metricool is optional and its credentials live only on your computer, never in the chat or the repo.
- The batch and the publisher are scheduled tasks (`pipeline/scheduled-tasks/`), on ChatGPT (Scheduled) or on Claude (Cowork tasks / Claude Code routines).

## Security and data protection

The important part first: **your data does not leave your computer** and **nothing is published without your approval**.

- **Your files are yours and local.** Voice, identity, achievements, pending items, drafts and settings live only in `datos/` and `sitio-local/`, folders excluded from GitHub by design. The public repository only carries generic content, and an automatic checker warns if personal data, a phone number, an email or a token were about to be uploaded by mistake.
- **The configuration site only exists on your computer.** It listens only on 127.0.0.1, sends nothing to any server, loads nothing external (fonts and images are embedded) and shuts itself down after 12 idle hours. Saving changes requires a session key generated at startup and requests from the site itself, and requests are size-limited. All of this is covered by automated tests.
- **Your approval is always explicit.** Neither the assistant nor the scheduled tasks can mark a draft as approved: you pick the news and approve the text yourself.
- **Credentials are not shared in the chat.** Metricool's (optional) go in a file on your computer.
- **Design from a web address is purely cosmetic.** It reads colors, fonts, text size and text color from that site; it never copies logos or images. The download is limited in size and time, executes nothing and rejects internal or tampered addresses (there are automated tests for this).
- **Discreet backups.** Saving settings keeps the last 8 versions of each file, for your user only; in Claude Code, each session copies your data so it can be recovered if an update leaves the folder empty. "Remember in this browser" is off by default.
- **Every release passes four automatic reviews before being published:** version consistency, privacy, security and user experience. The tests are in `pipeline/scripts/` and you can rerun them.

Scope, honestly: the above is tested locally (the site and the scripts). The installation paths follow OpenAI's and Anthropic's official documentation; it is not possible to test every platform on every plan.

## Folder structure

```
radar-Innero/
├── .claude-plugin/             ← manifest and marketplace for Claude (claude.ai, Cowork, Claude Code)
├── .codex-plugin/              ← manifest for ChatGPT/Codex
├── .agents/plugins/            ← marketplace for ChatGPT/Codex
├── README.md · LICENSE · NOTICE.md · CHANGELOG.md · BOOTSTRAP_PROMPT.md
├── sitio/                      ← the plugin's site (generic) · sitio-local/ = yours (not published)
├── panel-linkedin.html         ← pipeline panel with your data (not published)
├── diseno/                     ← design system (colors, fonts, images), editable by hand
├── defecto/                    ← default report and a copy of the Innero design
├── datos/                      ← your md files (personal, not published)
│   ├── 00-ajustes/             ← first name and site title
│   ├── 01-identidad/ · 02-voz/ · 03-logros/ · 04-pendientes/
│   ├── 05-fuentes/             ← your Innero Impacto report (not edited)
│   └── 06-linkedin/            ← sectores.json, criteria, calendar, news/, drafts/, record
├── hooks/                      ← Claude Code: starts your site and the ask-every-10-minutes reminder
├── pipeline/                   ← scripts/ · scheduled-tasks/ · config/ · sample-data/
├── docs/                       ← ChatGPT and Claude guides, technical docs, Innero design
├── plantilla/                  ← empty datos/ structure, to start from scratch
└── skills/                     ← six skills, each with its references/
```

## Your Innero Impacto report

The plugin works with your report. You load it from your configuration site (the "You" tab) or during the guided setup; if you do not have one, use the sample report in `defecto/` and the skills will warn you it is not yours.

## The design

The design lives in `diseno/`, outside the core, and by default it is Innero's. To change it, paste the address of a public site you like into your site's Design section: it takes its colors, fonts and text size (never logos or images), and the previous copy is kept in case you want to go back. More detail in `diseno/LEEME.md`.

## Credits

- **RADAR methodology and Innero Impacto:** Arancha Ruiz Bachs (Innero, innero.pro). This plugin does not distribute the methodology: it builds on the report each person already has.
- **LinkedIn pipeline:** adapted from linkedin-pipeline, by Alfonso Sainz de Baranda (Growth4U, MIT license). Full credits in `NOTICE.md`.
- **Plugin author:** Valentin Ruiz, MIT license (`LICENSE`).
- Innero's icons and images belong to Innero and there is no record of redistribution permission: confirm it with Innero before republishing.
- Every text the plugin generates is a draft for its author to review.

## Technical documentation

The details (regenerating the site, the scripts, the variables, the tests and how to publish your copy on GitHub) are in `docs/tecnico.md`. The full installation guides are in `docs/guia-chatgpt.md` and `docs/guia-claude.md` (in Spanish).

## Support and privacy

Questions, bugs or suggestions? Post them on the repository's support board: [GitHub issues](https://github.com/varuvi/radar-Innero/issues). For security reports, use the private channel in [SECURITY.md](SECURITY.md).

The privacy policy is in [PRIVACY.md](PRIVACY.md) ([versión en español](PRIVACIDAD.md)): your data lives on your computer, nothing reaches the author's servers, and only what you decide leaves (for example, the post you approve for scheduling with Metricool).
