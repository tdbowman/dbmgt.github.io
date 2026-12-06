# Databases, Equity, and Justice

All semester, *Data & Society* boxes have asked one question: **who is in this data, who is missing from it, and who decided?** This chapter answers it directly. It's organized around five issues, and for each one it names the database concepts you already know that make it a technical problem as well as a social one.

| Issue | The database concepts underneath it |
|---|---|
| 1. Who gets counted, and how | Schema design, data types, constraints, categories, `NULL` |
| 2. The digital divide | Access, interfaces, performance, where data is collected |
| 3. Bias in data and algorithms | Historical data, proxies, aggregation, joins |
| 4. Misinformation and information literacy | Provenance, data quality, audit trails, authority |
| 5. Policies that sort people | Rules encoded as queries, thresholds, triggers |

The [Justice Lab](justice-lab.md) that follows has you investigate each of these in the Prairie Lakes database with SQL.

## 1. Who gets counted, and how

> Classification systems are "invisible, erased by their own success." — paraphrasing Bowker and Star, *Sorting Things Out* (1999)

Every table is a classification system. When you choose columns, types, and allowed values, you decide what kinds of people and things the system can recognize. People who fit the categories become easy to count and serve; people who don't fit become errors, exceptions, or invisible.

### Names

In Module 1 you saw that PLPL stores `given_name` and `family_name` (both optional) plus a required `display_name`. That's deliberate. Many real systems assume:

- everyone has exactly one first name and one last name;
- names contain only the letters A–Z;
- the family name comes last;
- names fit in 20 characters.

Each assumption fails for millions of people: people with one name (common in Indonesia and parts of South India), people with two family names (common in Spanish-speaking countries), people whose family name comes first (Chinese, Japanese, Korean, Hungarian), names with accents or apostrophes (*José*, *O'Brien*, *Søren*). In the lab you'll count how many PLPL patrons a "simple" validation rule would have rejected. The answer is a large share of them.

### Categories for identity

Fields for gender, race, ethnicity, or disability are the most consequential categories a database can hold.

- **A fixed list always leaves someone out.** A `gender` column that allows only `'M'` and `'F'` excludes nonbinary people. A race field with five options forces multiracial people to choose one or "Other."
- **Categories change.** In 2024 the U.S. Office of Management and Budget revised its federal race and ethnicity standards, combining race and Hispanic/Latino origin into one question and adding a Middle Eastern or North African category. Every database built on the old categories had to decide what to do with its existing records.
- **Collecting is itself a choice.** PLPL doesn't record gender or race at all. That protects patrons' privacy, but it also means PLPL can't check whether its services reach every group equally. There's no neutral option, only trade-offs to make deliberately.

Good practice when you must collect identity data: make it **optional**; let people **describe themselves** (allow multiple selections, plus a free-text option); explain **why** you're asking and who will see it; and store it so it can be **updated**.

### Subject headings: the library's own categories

Libraries know this problem intimately. For decades, the Library of Congress Subject Headings used "Illegal aliens" for materials about undocumented immigrants. After years of advocacy by students and librarians, and a political fight that reached Congress, the Library of Congress announced in November 2021 that it would replace "Aliens" with "Noncitizens," and "Illegal aliens" with the combination "Noncitizens" and "Illegal immigration."

Notice what normalization does here. In PLPL, subject headings live in their own `subjects` table and titles link to them through `title_subjects`. Changing a heading is a **one-row `UPDATE`**, and every linked title follows automatically. In a poorly designed system where the heading text is copied into every catalog record, the same change means rewriting thousands of rows, and missing some. Good design makes it easier to correct harmful language.

## 2. The digital divide

The **digital divide** is the gap between people who have reliable internet access, devices, and digital skills and those who don't. It follows familiar lines: income, age, disability, language, and rural versus urban location.

For databases, the divide matters in three ways:

1. **Who can reach the system.** A library service that's online only, or that needs a fast connection, a recent phone, or an email address, excludes the patrons who most need the library. In PLPL, 16% of patrons have no email address on file. A "reset your password by email" design locks them out.
2. **Who appears in the data.** People who rarely use online services leave fewer records. Data-driven decisions then underweight them. ("Usage of the mobile app is low in Southside, so we won't invest there.")
3. **Who relies on public infrastructure.** Where home internet is scarce, the library *is* the internet. In the lab you'll measure how much harder PLPL's public computers work in neighborhoods with less home internet.

## 3. Bias in data and algorithms

Data describes the world as it was recorded, and the world is unequal. Systems built on that data tend to repeat the inequality, often while looking objective.

- **Historical bias.** A model trained on past hiring, lending, or policing decisions learns the patterns of past discrimination. In 2016, ProPublica reported that COMPAS, a risk-assessment tool used in U.S. courts, falsely flagged Black defendants as future criminals at almost twice the rate of white defendants.
- **Representation bias.** In the *Gender Shades* study (2018), Joy Buolamwini and Timnit Gebru found that commercial facial-analysis systems misclassified darker-skinned women far more often than lighter-skinned men, because the training data contained far fewer of them.
- **Proxies.** Removing a sensitive column doesn't remove the bias. ZIP code, for example, is strongly tied to race in U.S. cities because of the history of redlining and segregation. A query that joins on neighborhood and treats some areas differently can discriminate without ever mentioning race.
- **Aggregation hides gaps.** A system-wide average can look healthy while one group is badly served. That's why the lab breaks every measure down by neighborhood: `GROUP BY` is an equity tool.

The questions to ask of any dataset: Who collected it, and why? Who is missing or under-counted? What does each column stand in for? What happens to people the data gets wrong?

## 4. Misinformation and information literacy

People treat databases as authorities: "it's in the system" usually ends the argument. That trust is earned only when the data is accurate, current, and traceable to its source.

- **Provenance.** Where did each value come from, and when? A record with no source, date, or author can't be evaluated. The `changed_by` and `changed_at` columns in the [audit trigger](../module08/triggers.md) are provenance.
- **Errors spread.** Once a wrong value is in a database, every report, export, and connected system copies it. Chicago's "gang database" (Module 1) shared designations with other agencies, and the errors spread with them.
- **AI makes it worse, and better.** Language models generate fluent text that can include invented facts and citations that don't exist. The remedy is the same skill librarians have always taught: check claims against **authoritative, curated databases** such as library catalogs, bibliographic indexes, and government data. A well-maintained database is one of the best defenses against misinformation, which raises the stakes for keeping it accurate.
- **Data voids.** When few trustworthy sources exist on a topic, the first results a search returns may come from whoever filled the gap, sometimes on purpose. Collections and catalogs that leave out some communities' materials create voids of their own.

Information literacy for databases means asking of any data: *Who made this? When? How? What's missing? Can I check it against another source?* (The SIFT method's "find better coverage" and "trace claims to the original" steps apply to datasets as well as articles.)

## 5. Policies that sort people: the case of library fines

Library policies are enforced by database queries. Consider a common rule: **a patron who owes $10 or more can't borrow.** In SQL it's one condition:

```sql
-- Who is blocked under a "$10 or more" rule?
SELECT p.patron_id, sum(f.amount) AS owed
FROM fines AS f
JOIN loans AS l ON l.loan_id = f.loan_id
JOIN patrons AS p ON p.patron_id = l.patron_id
WHERE f.paid_on IS NULL AND NOT f.waived
GROUP BY p.patron_id
HAVING sum(f.amount) >= 10;
-- In PLPL today this returns no one: every unpaid fine was waived on July 1, 2025.
-- The Justice Lab reconstructs who was blocked just before that date.
```

The rule treats everyone the same. Its **effects** don't fall evenly. A $10 fine is a nuisance for one family and a real barrier for another, and children borrowing on a parent's card can lose access for something they didn't control.

Libraries noticed. In January 2019, the American Library Association passed a resolution calling monetary fines "a form of social inequity" and urging libraries to move toward eliminating them. Chicago Public Library found that about 30% of people on the city's South Side couldn't check out materials because they had reached the $10 limit, and it went fine-free on October 1, 2019, clearing outstanding debt as well.

PLPL went fine-free on **July 1, 2025**, and waived all unpaid fines. In the lab you'll measure who was blocked before the change and how borrowing changed after it.

## Designing for justice: a checklist

Use these questions when you design or evaluate any database, including your Assignment 2 plan:

1. **Purpose**: What decisions will this data support? Who benefits, and who could be harmed?
2. **Minimization**: Are we collecting only what we need? How long will we keep it? (Libraries have a long tradition here: many delete a patron's borrowing history when items are returned.)
3. **Categories**: Who doesn't fit our types, constraints, and allowed values? Are identity fields optional and self-described?
4. **Access**: Can people without home internet, an email address, or English as a first language use the system?
5. **Correction**: Can people see the data about them and fix mistakes? Is there an audit trail?
6. **Disaggregation**: Do we check outcomes group by group, not just overall?
7. **Documentation**: Is the dataset documented: its source, collection method, known gaps, and intended uses? (Gebru et al. call this a *datasheet for datasets*.)
8. **Participation**: Did the people the data describes have a say in the design?

## Discussion questions

1. Pick a form you filled out recently (a job application, a medical intake form, a library card application). Which fields would you change, and why?
2. PLPL doesn't record race or gender. Argue for and against collecting them, from the point of view of (a) a patron and (b) a library director applying for a grant to serve underserved communities.
3. Your library's vendor offers an AI "recommended for you" feature trained on borrowing history. What would you want to know before turning it on?
4. Where in your own Assignment 2 design could someone be excluded by a constraint, a required field, or a data type?

```{admonition} AI check
:class: tip
**What AI tools do here.** AI systems recommend, rank, and summarize people's data, and they learn the biases in it.

**What you need to know to check them.** Disaggregation, proxy variables, and provenance. These are the tools for auditing an AI system's data, not just your own queries.

**Try it.** Your library's vendor offers an AI "recommended for you" feature trained on borrowing history. Using this chapter, list three things you'd check first. (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- Bowker, G. C., & Star, S. L. (1999). *Sorting things out: Classification and its consequences.* MIT Press.
- D'Ignazio, C., & Klein, L. F. (2020). *Data feminism.* MIT Press. Free online at [data-feminism.mitpress.mit.edu](https://data-feminism.mitpress.mit.edu/)
- Noble, S. U. (2018). *Algorithms of oppression: How search engines reinforce racism.* NYU Press.
- Benjamin, R. (2019). *Race after technology: Abolitionist tools for the New Jim Code.* Polity.
- Eubanks, V. (2018). *Automating inequality: How high-tech tools profile, police, and punish the poor.* St. Martin's Press.
- Buolamwini, J., & Gebru, T. (2018). Gender shades: Intersectional accuracy disparities in commercial gender classification. *Proceedings of Machine Learning Research, 81*, 77–91.
- Gebru, T., et al. (2021). Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92.
- Angwin, J., Larson, J., Mattu, S., & Kirchner, L. (2016, May 23). Machine bias. *ProPublica.*
- American Library Association. (2019). *Resolution on monetary library fines as a form of social inequity.*
- Baron, J., & Broadley, S. (Directors). (2019). *Change the subject* [Documentary]. Dartmouth Digital Library Program.
- Golebiewski, M., & boyd, d. (2019). *Data voids: Where missing data can easily be exploited.* Data & Society.
- McKenzie, P. (2010). *Falsehoods programmers believe about names.* [kalzumeus.com](https://www.kalzumeus.com/2010/06/17/falsehoods-programmers-believe-about-names/)
