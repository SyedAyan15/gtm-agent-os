---
name: new-client
description: Sets up a new client in this project by reading their website, asking the user what is missing, defining who fits, and drafting their emails. Use when the user wants to add, onboard or set up a client.
argument-hint: '[client name] [website]'
---
# Set up a client

Input: $ARGUMENTS

The quality of every list depends on this. Be thorough, and never fill a gap with a guess.

1. **Create the folder.** `python Scripts/new_client.py "<client>"`. If it exists, continue with what is there.
2. **Learn before asking.** Read the client's website with `python Scripts/read_websites.py --url <page>`, several pages. Note what they sell, to whom, and what proof is really there. Read anything the user gives you: old emails, call notes, results of earlier campaigns.
3. **Ask the user only what you could not find.** A few questions at a time, in plain words. You need all of these:
   - The one thing the emails should offer, and what happens when someone says yes
   - Which companies are the best customers, and which look similar but never buy
   - Which roles decide
   - Region, days and hours for sending
   - Every earlier campaign, so nobody is emailed twice
   - Whether colleagues should be paused when one person replies
   - What proof may be used, and what must never be said
   - Who approves copy and who starts campaigns
4. **Write `Context/`** with no `[FILL IN]` left. `Clients/example-client` shows the level of detail. Spend the most care on `fit.md`: one deciding question, a clear NOT list, and the hard cases.
5. **Set `config.json`.** Choose the extra fields the emails need. Most clients need `Audience` and `Company Type`. Put words that appear in useful page addresses for this industry in `page_words`, such as `locations` or `projects`.
6. **Test `fit.md`** on five real companies the user names, some that fit and some that do not. Read their sites and decide without being told the answer. Where you and the user disagree, make `fit.md` clearer.
7. **Draft the emails** with the `email-copywriter` agent. Show the user both versions as complete emails. Change them until the user is happy. Only after a clear yes, set the status in `emails.md` to **locked**.
8. **Finish:** `python Scripts/check_setup.py "<client>"` must say READY.

Tell the user the client is ready, and that the next step is `/new-list`.
