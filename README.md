# GTM Agent OS

A team of AI agents that turns a raw lead list into a researched, personal, checked email campaign. It works for any client. Each client gets their own folder with their own rules, emails and data, and the agents adapt to it.

It runs in [Claude Code](https://code.claude.com/docs) and builds draft campaigns in Smartlead. **A person always presses start.**

## What it does
You give it a CSV of leads. It opens every company's website, decides who fits, picks the right people, writes a true first line for each company, checks its own work and loads a draft campaign.

| # | Agent | Its one job |
|---|---|---|
| 1 | [list-prep](.claude/agents/list-prep.md) | Cleans the list and removes anyone already contacted |
| 2 | [website-researcher](.claude/agents/website-researcher.md) | Reads every company's website and decides fit, with a quote as proof |
| 3 | [web-researcher](.claude/agents/web-researcher.md) | Settles unclear companies and rechecks everyone left out |
| 4 | [contact-filter](.claude/agents/contact-filter.md) | Keeps the right people |
| 5 | [name-normalizer](.claude/agents/name-normalizer.md) | Shortens company names to what people say |
| 6 | [opening-line-writer](.claude/agents/opening-line-writer.md) | Writes the first line from a real, sourced fact |
| 7 | [quality-checker](.claude/agents/quality-checker.md) | Opens the sources again and reads every line |
| 8 | [smartlead-loader](.claude/agents/smartlead-loader.md) | Builds the draft campaign |
| 9 | [smartlead-checker](.claude/agents/smartlead-checker.md) | Compares the campaign with the file, person by person |

The [email-copywriter](.claude/agents/email-copywriter.md) writes each client's emails during setup.

## Set up, once
You need Claude Code, Python 3.9 or newer, and Git. On Windows, install [Git for Windows](https://git-scm.com/download/win).

```
git clone https://github.com/SyedAyan15/gtm-agent-os.git
cd gtm-agent-os
python -m pip install -r requirements.txt
python Scripts/check_setup.py
```

On a Mac or Linux, the command may be `python3`.

**Connect Smartlead.** In Claude, open Settings, then Connectors, and add a custom connector named `Smartlead` with the address `https://mcp.smartlead.ai/mcp`. Sign in when asked. Details are in the [Smartlead guide](https://helpcenter.smartlead.ai/en/articles/468-how-to-connect-smartlead-with-claude). Never put an API key in this folder.

Without Smartlead, everything up to the final CSV still works. See [Playbook/smartlead.md](Playbook/smartlead.md).

## Use it
Open the folder in Claude Code.

**1. Add a client.** Claude reads their website, asks you what it could not find, writes the rules for who fits, and drafts the emails with you.
```
/new-client "Client Name" https://theirwebsite.com
```

**2. Run a list.** The first list starts with a small pilot, so you can correct it before the full run.
```
/new-list "Client Name" "path/to/leads.csv" "US - Google"
```

**3. Start the campaign** yourself, in Smartlead.

The CSV needs a first name, last name, job title, work email, company name and website. Common column names are recognised. Others can be set in the client's `config.json`.

## What is in here
| Folder | What it holds |
|---|---|
| [Clients](Clients/) | One folder for each client: who they are, their emails and their lead lists |
| [Playbook](Playbook/) | How the agents research, write, name, choose people and build campaigns. The same for every client |
| [Scripts](Scripts/) | Small programs that read websites, count, check and compare. They never decide who fits |
| [.claude](.claude/) | The ten agents, the two commands, and the guard that stops accidental sending. Claude Code needs this exact name |

Inside each client's folder:

| Folder | What it holds |
|---|---|
| `Context` | What the client sells, who fits, campaign settings |
| `Copies` | Their emails |
| `Data` | Final files only, one for each campaign |
| `Work` | Everything in progress: website text, proof, and who was left out and why |
| `config.json` | Their email fields, line length and other settings |

See the [example client](Clients/example-client/) for a filled-in one.

## What keeps the quality high
- **No proof, no entry.** Every company kept has a quote from a real page. LinkedIn and databases are refused as proof.
- **Two looks.** Everything left out is checked again by a different agent.
- **Nobody skipped.** The final file is not built until every company and person has a decision.
- **Facts are checked again.** The source pages are reopened and each quote is looked for.
- **Only checked files are uploaded.** If the file changes after the check, the upload is refused.
- **No accidental sending.** A guard blocks the tools that start, stop or delete campaigns.

[Playbook/lessons.md](Playbook/lessons.md) lists the real mistakes behind these.

## Client data stays private
Client folders hold names and emails, so Git ignores everything in `Clients/` except the template and the example. That also means **they are not backed up by Git**. Back them up somewhere private. Follow the email and privacy laws of the countries you send to.

## Good to know
- Research takes time and Claude usage. The pilot shows you both before a big list.
- Some websites block automated reading. The agents respect that and use other public pages.
- The agents are careful, not perfect. Read the five sample emails before you start a campaign.

## Check the scripts
```
python -m unittest discover -s Scripts/tests
```
