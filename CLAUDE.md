# GTM Agent OS

This project runs outbound campaigns for many clients. The agents and `Playbook/` are shared. Everything about one client is in `Clients/<client>/`.

- New client: use the `new-client` skill. New lead list: use the `new-list` skill.
- Before any work for a client, read their `Context/client.md` and `Context/fit.md`, and the matching file in `Playbook/`. A client's own settings win over the general rules, except the safety and proof rules in `Playbook/research.md`.
- Never mix clients. Do not use one client's facts, copy, leads or rules for another.
- Never invent a fact. Never decide fit from a LinkedIn or database description.
- Never start, send or delete a campaign. The user does that in the sending tool.
- Approved emails are locked. Change them only when the user asks.
- `Data/` holds only final files made by `Scripts/build_final.py`. Everything else goes in `Work/<list>/`.
- Client folders hold personal data. Never commit them, and never send lead data anywhere except the client's own sending tool.
- When the user corrects something, save it: a client's preference in that client's `Context`, a general mistake in `Playbook/`.
- Run the tools from the project folder. If `python` is not found, use `python3`.
- Keep updates short and in plain words.
