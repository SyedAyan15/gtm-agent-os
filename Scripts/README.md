# Scripts

Run from the project folder. The agents run these for you.

| Script | What it does |
|---|---|
| `check_setup.py` | Is this computer, and one client, ready? Finds unfinished parts and broken email fields |
| `new_client.py` | Makes a client folder from the template |
| `prepare_list.py` | Splits a list into companies, people and batches, and removes repeats and earlier contacts |
| `read_websites.py` | Opens each company's website and saves the useful pages |
| `build_final.py` | Joins the agents' answers. Refuses if anyone was skipped or proof is missing |
| `check_list.py` | Checks every name, line and email. `--proof` opens the source pages again |
| `upload_batches.py` | Prepares the upload, only for a file that passed the check |
| `compare_campaign.py` | Compares a campaign export with the final file |
| `common.py` | Shared parts used by the others |
| `tests/` | Automatic tests for these scripts. Only needed if you change one |

They read, count and compare. They never decide whether a company fits.
