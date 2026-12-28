# Outage patterns

What 172 public outage reports say about the part after something breaks.

**In 51 of the 172 (30%), the recovery made the outage longer or wider.**

- In 28, a step someone (or an automated system) took during the response backfired.
- In 23, returning traffic, retries, a backlog or mass restarts overwhelmed the system again.

The useful part is [CHECKLIST.md](CHECKLIST.md): 10 questions to ask before you apply a fix, each tied to a real incident.

## Other counts

- 84 of 172 (49%) started with a deliberate change: config (34), a manual operation (30) or a code deploy (20).
- The safeguards most often reported as missing, or added afterwards, were detection (53), overload control (52), isolation (45) and input validation (38). Treat these as minimums; see below.
- Without Cloudflare, Google, Amazon and GitHub, the recovery figure is 26 of 94 (28%).

## Method

1. Took 240 links from [danluu/post-mortems](https://github.com/danluu/post-mortems). Thank you to its contributors.
2. Dropped 68: unreadable or very short pages, three pages over 12,000 words, and pages that do not explain a software service incident. Every one is listed with a reason in `data/excluded.json`.
3. AI agents read each remaining report in full and filled in the fields in [CODEBOOK.md](CODEBOOK.md).
4. Every safeguard label and every "recovery made it worse" claim needed an exact quote. A script confirmed that all 416 quotes appear in the source text.
5. A different, stronger model coded 40 random reports again without seeing the first answers.

| Field | Agreement | Cohen's kappa |
|---|---|---|
| What started it | 95% | 0.94 |
| Recovery made it worse | 95% | 0.90 |
| Safeguard labels | 95% | 0.85 |

Both disagreements about recovery were cases the first pass had not counted. The first pass also missed about one in five of the safeguard labels the second coder found, mostly `isolation`, so those counts are low.

## Limits

- This is not a sample of all outages. Companies choose what to publish, and the source list is hand-picked. Say "in these reports", not "in all outages".
- 78 of the 172 reports come from four companies.
- The coders were AI models. Agreement between them shows consistency, not proof. The action/surge split was made by one AI reviewer reading the quotes.
- "Longer or wider" covers mild cases, such as a recovery that ran slower than it should have.

## Prior work

LLMs have been used to classify public incident reports before, including [fault types across 7,804 reports](https://repository.tudelft.nl/file/File_6ec9414f-6653-4bc7-826b-7d4f82b9a279?preview=1) at TU Delft, and a related thesis covers [which fixes teams used](https://repository.tudelft.nl/file/File_f302aa1b-fa6d-49cb-a194-c3a55e60abec?preview=1). This project asks a different question: how often did the recovery itself make things worse?

## Files

- `data/findings.json`: one entry per report, with link, summary and labels
- `data/recovery_kinds.json`: how the 51 recovery cases were split
- `scripts/`: fetch, quote check, agreement and counting (Python standard library only)

Report text and quotes are not included, because they belong to their publishers.
