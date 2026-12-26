---
name: new-list
description: Runs a lead list for one client from raw CSV to a checked draft campaign, using the project's agents in order. Use when the user gives a lead CSV or asks to run, research, personalise or load a list.
argument-hint: '[client] [path to csv] [list name]'
---
# Run a list

Input: $ARGUMENTS

You lead the agents. You start them, check their files and keep the user informed in short, plain updates. Agents cannot ask the user anything, so questions come from you.

**Before you start:** `python Scripts/check_setup.py "<client>"` must say READY. If not, finish `/new-client`. If the client or list name is missing, work it out or ask. A list name looks like `US - Google`.

| Step | Who | Must be true before moving on |
|---|---|---|
| 1 | `list-prep` | Everyone is in `contacts.csv`, compared with all earlier campaigns |
| 2 | You run `python Scripts/read_websites.py "<client>" "<list>"`, then one `website-researcher` per batch | Every company has one verdict |
| 3 | `web-researcher`, on everything that is not a clear FIT, plus the FITs the first agents were least sure of | Every id you sent has a row in a `second-look` file |
| 4 | `contact-filter`, one only | Everyone at a FIT company is KEEP or DROP |
| 5 | `name-normalizer`, one only | Every company with people to keep has a short name |
| 6 | One `opening-line-writer` per batch | Every company with people to keep has a line with proof. If a writer reports that one no longer fits, read the proof and give it a NOT row in a new `second-look` file |
| 7 | `quality-checker` | `check_list.py --proof` says PASSED |
| 8 | `smartlead-loader` | Uploaded count equals the file |
| 9 | `smartlead-checker` | 0 differences, status DRAFTED |

## First list for a client: do a pilot
Before researching everything, take the first batch through steps 2, 3 and 6. Show the user 10 companies you kept, 10 you left out with reasons, and 10 opening lines inside the full email. Put their corrections in `fit.md` or `config.json`, and redo the pilot if much changed. Then run the rest. This is where most mistakes are found cheaply.

## How to run it
- Always give each agent the client, the list name, its batch number and, where needed, the ids.
- Run steps 2, 3 and 6 in parallel, about 6 agents at a time. Give each a different number NN, so they never write the same file.
- Give the `web-researcher` ids only, never the earlier reasons. About 25 ids each, and number these groups 01, 02 and so on, separate from the batches.
- Check the files yourself after each step. Agents can report more than they did. Compare the ids, and read a few rows against the source.
- If companies were skipped, send those ids out again. Never fill a gap yourself by guessing.
- Everything is saved in `Work/<list>/`. If a run stops, look at which files exist and continue from there.
- Before step 8, tell the user how many people and companies are in, how many were left out and why, and show five complete emails, or all if there are fewer. Then wait for a yes, unless they already asked you to load it.
- After step 9, add the campaign to the table in the client's `campaigns.md`, and tell the user it is a draft they can start in Smartlead.

## Never
- Start a campaign.
- Decide fit from a description, or let a script decide.
- Ask the user to look companies up.
- Change locked emails.
- Edit a tool or a rule to make an error go away.
- Put anything except final files in `Data`.
