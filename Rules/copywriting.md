# Copywriting rules

Each client has their own emails in `Copies/emails.md`. These rules apply when writing or changing them.

## Email 1
Four short parts, about 50 to 80 words in total.
1. **Opening line:** `{{Opening Line}}`, written for each company.
2. **The bridge:** what the client offers, said through the reader's own customers or problem.
3. **Proof or an easy way to judge:** only something real, such as sending examples. Never an invented client, number or result.
4. **One easy question** that can be answered with yes or no.

Write two versions with a different angle. For example, version A asks a direct "if you could" question, and version B starts from how companies like theirs do it today.

## Email 2
Sent 3 days later in the same thread, without a subject. Its job is to make people read Email 1. Two or three lines: point to the note below, say the offer in one line, ask one easy question.

Two emails are the default. Add a third only when it says something new.

## Subject line
Two to four plain words that sound like a colleague wrote them. Use the short company name or their own world. No "Quick question", no clickbait, no "Re:" on a first email.

## Style
- Sounds like one person writing to another. Read it aloud.
- More about them than about us.
- Short sentences, everyday words, one idea in each.
- No long dashes, bold text, bullets, images or links.
- None of these: "I hope this finds you well", "just following up", "touching base", "circling back", "game-changer", "unlock", "leverage", "seamless".

## Fields and spintax
- `{{Double braces}}` are filled for each person. Every field used must be a standard one or be listed in `config.json`.
- `{one|two|three}` lets the sending tool pick one version. Every mix must read correctly with every other mix.
- Test with the longest and shortest real values, and with one-word and two-word company names.
- The sentence after `{{Opening Line}}` must follow naturally from any line that obeys `opening-lines.md`.

Once the user approves the emails they are **locked**. Agents do not change them.
