# Smartlead rules

**Agents build drafts. A person starts every campaign, inside Smartlead.** A guard in `.claude/settings.json` blocks the tools that start, stop or delete campaigns.

## Default settings
The client's `Context/campaigns.md` can change any of these.

| Setting | Default |
|---|---|
| Email type | Plain text |
| Open and click tracking | Off |
| Stop | When the person replies |
| Pause colleagues when one person replies | Ask the client once, then write the answer in `campaigns.md` |
| Time between emails | 20 minutes |
| New people a day | 100 |
| Follow-up share | 50% |
| Matching by mailbox provider | Off |
| Start time | Empty |

## Building
- One campaign for each region and list. Splitting by mailbox type (Google, Microsoft, other) helps compare results. Put small lists together.
- Name it `<Client> - <Region> - <Type>`.
- Smartlead keeps numbers and days in its own format: days are 0 for Sunday to 6 for Saturday, times are 24-hour, and the time zone is written like `Europe/London`.
- Email bodies are HTML. Put each paragraph in its own `<div>` with a `<br>` between them.
- Email 1 has delay 0. Email 2 has delay 3 and an empty subject, so it stays in the thread.
- Saving a sequence replaces all of it. Always send every step.
- Upload up to 100 people at a time and read the "Uploaded X of Y" line each time.
- After a timeout, read what is there before trying again.
- Only mailboxes that can send and have finished warming up are attached.

## Using another sending tool
Everything up to the final file in `Data` works without Smartlead. Import that CSV by hand and map `Final Email`, `Clean First Name`, `Clean Last Name`, `Clean Company Name`, `Opening Line` and the client's own fields. Then export the campaign and run `Scripts/compare_campaign.py` on it. The export needs the columns `email`, `first_name`, `last_name`, `company_name` and `custom_fields`, or one column for each field.
