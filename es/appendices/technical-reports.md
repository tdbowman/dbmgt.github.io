# Writing Technical Reports

Assignments 1 and 3 ask for a **technical report**. A technical report is not an essay and not a lab notebook. It's a document written for a specific reader who needs to **understand what you found and act on it**, and who doesn't have time to rerun your work.

## Know your reader

Before you write anything, answer two questions:

1. **Who is reading?** In Assignment 1 it's a library board: smart, busy, and not database experts. In Assignment 3 it's a technical lead who knows SQL and wants proof that your changes helped.
2. **What will they do with it?** Decide where to spend money? Approve a design? Change a policy?

Write for that person. A board member needs "Weekend visits at the Mission branch grew 18% in two years, faster than any other branch," not a screenshot of 40 rows of query output.

## Structure

Use headings. A reader should be able to skim the headings and know the whole story.

| Section | What goes in it | Length |
|---|---|---|
| **Title page** | Title, your name, course, date | |
| **Executive summary** | The 3 to 5 most important findings and what you recommend, in plain language. Write this **last**. | ½ page |
| **Introduction** | The question or problem, the dataset (source, size, time span), and the scenario | ½ page |
| **Data and design** | Your ERD, how you normalized (and to which normal form), important type and key choices, and every data-cleaning decision | 1 page + ERD |
| **Methods** | How you answered each question: the approach, the tables involved, any assumptions | short |
| **Findings** | One subsection per question: the answer, the evidence (a table or chart), and the SQL in an appendix or code block | most of the report |
| **Optimization** | What you tuned, with before/after `EXPLAIN ANALYZE` evidence (see [Performance Tuning](../chapters/module08/performance-tuning.md)) | as needed |
| **Limitations** | What the data can't tell you, and what might be wrong | short |
| **Recommendations / next steps** | What the reader should do, based on the findings | short |
| **References** | APA style, for anything you cite | |
| **Appendix** | Full SQL, extra tables, extra screenshots | |

## Make numbers meaningful

Raw counts rarely mean anything to a reader. Give them something to compare against:

| Weak | Strong |
|---|---|
| "Southside had 15,188 loans." | "Southside handled 23.7% of all loans, more than any other branch, with the smallest collection in the system." |
| "There were 3,179 fines." | "Fines fell on lower-income neighborhoods: Cedar Park patrons received about 7 times as many fines per patron as Old Town patrons." |
| "The query is faster now." | "The query dropped from 1.88 ms to 0.09 ms (about 20× faster) after indexing `patron_id`." |

**Calculate in SQL, not by hand or in Excel.** Use `count()`, `sum()`, `avg()`, percentages with window functions (`100.0 * count(*) / sum(count(*)) OVER ()`), and `round()`. Your SQL is your evidence: anyone can rerun it and get the same number.

**Anchor every claim to a number.** "Usage increased a lot" invites the question "how much?" Answer it before the reader asks.

## Show evidence well

- **Tables of results**: trim to the rows that matter, give columns readable names (`AS "Loans per patron"`), and round sensibly.
- **Charts**: one idea per chart; label the axes and units; title it with the finding ("Hold waits are longest at Eastgate and Southside"), not the topic ("Hold waits by branch").
- **Screenshots**: only when they prove something (a successful import, a plan, a trigger firing). Make sure the text is **readable**: crop tightly and zoom in. A screenshot your reader has to squint at is worse than none.
- **SQL**: format it consistently, with one clause per line and comments explaining *why*. Put long queries in an appendix and refer to them ("Query 3, Appendix A").

## Write about limitations honestly

Every dataset has gaps. Saying so makes your report **more** credible, not less:

- *Coverage:* "The dataset includes only patrons who registered after 2003."
- *Definitions:* "A 'visit' is a checkout; people who came in only to use computers aren't counted."
- *Quality:* "312 records had no branch and were excluded (0.4% of the total)."
- *Causation:* "Usage rose after the renovation, but other changes happened at the same time, so we can't say the renovation caused the increase."

## Checklist before you submit

- [ ] The executive summary states findings and recommendations a non-expert can understand.
- [ ] Every question you posed has an answer with a number.
- [ ] Percentages, averages, or comparisons accompany raw counts.
- [ ] Your ERD is included and matches your actual tables.
- [ ] Every cleaning decision is listed.
- [ ] Performance claims have before/after evidence.
- [ ] All SQL runs top to bottom on a **fresh** database (test it!).
- [ ] Screenshots are readable.
- [ ] Limitations are stated.
- [ ] Citations and references follow APA.

## Lecturas opcionales

- The Institution of Engineering and Technology. *Technical report writing* (guidance PDF). [theiet.org](https://www.theiet.org/media/5182/technical-report-writing.pdf)
- American Psychological Association. *APA Style for beginners.* [apastyle.apa.org/beginners](https://apastyle.apa.org/beginners)
- Knaflic, C. N. (2015). *Storytelling with data: A data visualization guide for business professionals.* Wiley.
