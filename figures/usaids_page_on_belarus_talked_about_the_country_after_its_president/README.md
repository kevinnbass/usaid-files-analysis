# USAID helped Belarus's opposition offer a plan for "after-Lukashenko"

![A cut-out of USAID's page on its program in Belarus. Marked in yellow: support for a movement that offers an alternative to the current regime, and help for the democratic forces with a reform agenda of after-Lukashenko Belarus. Below it, the government's spending site on the same award number: OVERSEAS ASSISTANCE, $24.6 million.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

USAID was the U.S. government's agency for foreign aid. Alexander Lukashenko is the president of Belarus. "The opposition" is our word; the page says "the Belarusian pro-democracy movement" and "the democratic forces".

## Belarus

The page is in USAID's "Disinformation Activity Data Sheet", a list of its programs against disinformation that several offices filled in ([page 13](https://www.usaid.gov/files/disinformation-activity-data-sheet-b61218963f8b.pdf)). Its program there is called Increasing Political Participation in Belarus, from April 2019 to September 2024.

> "USAID’s strategic approach is to support the Belarusian pro-democracy movement who offer Belarusians an alternative to the current regime."
>
> "It also helps the democratic forces to present/ communicate an alternative to Belarusians, who demand political change and offer an alternative reform agenda of after-Lukashenko Belarus."

It gives its objective, too: "To that end, the activity provides technical assistance to pro-democratic forces in Belarus."

The page was marked SBU, "sensitive but unclassified". On the copy that the government released, the mark is struck out.

## The money

The page carries the award number 72011319LA00001. USAspending.gov, the government's spending site, has this under it ([the award](https://www.usaspending.gov/award/ASST_NON_72011319LA00001_072), read on December 30, 2026):

| What | On the spending site |
| --- | --- |
| Description | OVERSEAS ASSISTANCE |
| Recipient | MISCELLANEOUS FOREIGN AWARDEES |
| Place of the work | BELARUS |
| First and last day | April 3, 2019, to September 30, 2024 |
| Committed | $24,570,460.00 |
| Paid out | $24,123,025.63 |

The page itself puts "$5 million" on the program and says "Part of larger award". So $24.6 million is what was committed under the award number, and not a sum for the reform agenda.

## Peru

A page on the Citizen Voices and Engagement Activity, June 2021 to December 2023, $2,346,445 for the whole program ([page 73](https://www.usaid.gov/files/disinformation-activity-data-sheet-b61218963f8b.pdf)). It "supports candidates and political parties to develop issue- based political platforms". It also trains journalists, sets up citizen assemblies and teaches civics in secondary schools.

## Sudan

On October 16, 2022, USAID wrote to Meta, the owner of Facebook: "Our Sudan partners would like to attend Facebook web-based trainings in fact checking and mis and disinformation" ([page 2](https://www.usaid.gov/files/re-proposed-sudan-training-participants-2ba49dc5bedd.pdf)). The e-mail lists seven organizations, most of them media groups. The last ([page 3](https://www.usaid.gov/files/re-proposed-sudan-training-participants-2ba49dc5bedd.pdf)):

> "Resistance Committees (RCs) are grassroots, neighborhood level political organizations"
>
> "RCs played a key role in the 2018 revolution, organizing non-violent collective action"

Meta's answer began: "This is amazing." The two sides then looked for a date in November.

## What USAID said about elections

A draft of answers for a hearing has the question whether USAID helps parties to affect the outcomes of elections ([page 12](https://www.usaid.gov/files/consolidated-q-a-a8cbdb8346b0.pdf)). The answer is no:

> "USAID programs support representative, multiparty systems; and USAID programs do not seek to determine election outcomes."
>
> "USAID’s electoral assistance supports democratic processes, not particular election outcomes."

## What speaks against a big reading

1. **Many people would call this support for democracy.** The page speaks of "the current regime", and of a movement that wants political change.
2. **The program says it was aimed at Russia, too.** "Assistance counters Russian narratives". And: "The primary goal is to increase participation in the political process."
3. **The sentence on "after-Lukashenko Belarus" is badly built.** We read it so that USAID helps the democratic forces present an alternative and offer a reform agenda. By its grammar, the ones who offer the agenda could also be the Belarusians who demand change.
4. **The list is unfinished.** On the Belarus page the field for the program's name says "$5 million". The offices sent in their parts from May 2021 to March 2022. The page doesn't have the word "draft"; the catalogue in this repository files the list as one.
5. **$24.6 million is the award and not this one program.** The page says $5 million. By May 24, 2021, the day beside the Europe office's part of the list, $4,253,460 had been committed under the number. So the $5 million may also be the award as it stood then.
6. **No party and no candidate is named on the page on Peru,** and help for them is one part of the program. "Ultimately, this activity aims to reduce Peruvians’ sense of alienation from political processes".
7. **The training for Sudan was on spotting false information.** The e-mail is a proposal: "If these topics and organizations are acceptable to you". It says that what the Resistance Committees did in 2018 was non-violent.
8. **The draft answers show their corrections.** The sentence on election outcomes is struck out in one place and put back further down the same page.

## The tables

- [The words, with document and page](tables/the_words.tsv)
- [The award on the spending site](tables/the_award.tsv)
- [What was committed by May 24, 2021](tables/committed_by_may_24_2021.tsv)

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the documents in one folder, under the names in [sources.tsv](sources.tsv), `--papers FOLDER` finds every quotation on its page again; that needs `pdftotext`. The draft answers are a scan: an AI model read their page 12 into text, and the two sentences were read again on the picture of the page. The cut-out on the card is the original print; the yellow is ours.
