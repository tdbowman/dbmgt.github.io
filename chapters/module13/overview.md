# Module 13: Databases, Equity, and Justice

## Overview

All semester you've been building the skills to design, query, and tune databases. This module asks what those databases do **to and for people**. We look at how schema choices decide who gets counted, how the digital divide shapes who appears in data, how bias enters data and algorithms, how databases can spread or stop misinformation, and how policies written as queries can sort people unequally. Then you'll put your SQL to work auditing the Prairie Lakes Public Library for equity.

## Watch: The Average Hides the Gap

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/module13-averages.html
:width: 100%
:label: module13-averages-animation

**Module 13 animation (0:56).** One system-wide number looks fine; broken down by branch, it reveals who waits longest. Pause anytime.
:::

:::{dropdown} Text version of the animation
**One number**

- Across the whole system, a hold takes about 18 days to fill. That sounds acceptable.

**GROUP BY branch**

- Break the same number down by pickup branch and the picture changes.

**Who waits**

- Patrons at Eastgate and Southside wait more than three weeks: about two and a half times as long as patrons at the Central Library.

**Add context**

- These two branches serve the lowest-income neighborhoods, and they have the smallest collections in the system.

**Pattern, not proof**

- This shows a pattern, not its cause. Collection size, demand, and distance all play a part. But a gap you never measure is a gap you never fix.

**Key idea:** Disaggregate. Averages hide who is left out. GROUP BY is an equity tool: break every important measure down by the groups you serve, and look at who is at the bottom.
:::

## Learning Objectives

By the end of this module, you will be able to:

- Explain how schema design (types, constraints, categories, required fields) can include or exclude people
- Describe the digital divide and how it affects both access to systems and representation in data
- Identify sources of bias in data (historical bias, representation bias, proxies, aggregation)
- Connect data provenance, quality, and auditing to information literacy and misinformation
- Use SQL (`GROUP BY`, `FILTER`, CTEs, `corr()`) to measure whether a service reaches groups equally
- Distinguish a pattern in data from its cause, and state the limitations of an analysis
- Apply a design-for-justice checklist to your own database designs

## Topics Covered

1. **Who gets counted, and how**: names, identity categories, subject headings
2. **The digital divide**
3. **Bias in data and algorithms**
4. **Misinformation and information literacy**
5. **Policies that sort people**: the library-fines case
6. **Justice Lab**: six SQL investigations of PLPL

## Assignments This Week

- **Read** [Databases, Equity, and Justice](databases-justice.md)
- **Complete** the [Justice Lab](justice-lab.md) and write the one-page memo to the PLPL Board
- **Discussion**: Bring one form, website, or system you've used that didn't fit you or someone you know. What database design choice was behind it, and how would you change it?

## Foundations First: AI and This Module

AI systems learn from data and act on people. Disaggregation, proxies, and provenance are the questions to ask before trusting them. Each chapter in this module ends with an **AI check**.

## What's Next?

Module 14 covers security and privacy: protecting the data we've decided to keep, and deciding what not to keep at all.

## Optional Readings

The chapter ends with a full list. If you read only one, read Chapter 1 of D'Ignazio and Klein's *Data Feminism* (free online). If you watch one thing, watch *Change the Subject* (2019, 54 minutes), about Dartmouth students and librarians who challenged a Library of Congress subject heading.

---

Begin with [Databases, Equity, and Justice](databases-justice.md).
