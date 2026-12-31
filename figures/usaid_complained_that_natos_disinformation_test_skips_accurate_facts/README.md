# USAID complained that NATO's disinformation test misses accurate facts that could be misrepresented

![A paragraph cut out of USAID's answer to the National Security Council, with the words "factually accurate information that could be misrepresented to discredit the US" marked yellow.](CARD__v2.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390__v2.png) · [1000 px](preview1000__v2.png)

In the summer of 2022 the staff of the National Security Council, which is part of the White House, looked at a NATO method for rating the risk of disinformation campaigns. The government's departments and agencies were to review the method by July 22 and to confirm support for trying it out. USAID, the agency for foreign aid, had a few recommendations. This is one of them, whole ([page 1](https://www.usaid.gov/files/soc-ii-r-ipc-usaid-response-22july2022-d51af1c54073.pdf)):

> "The NATO Risk Assessment only addresses mis/dis-information and does not take into account factually accurate information that could be misrepresented to discredit the US (such as discrediting our foreign policy in Ethiopia) or extreme speech which could contribute to offline harm and even violence."

So the complaint has two parts. The test leaves out accurate information that somebody could misrepresent, and it leaves out extreme speech.

## What the test was for

The same page says it: "D/As will review the NATO risk assessment framework and confirm support to pilot its use in analysis of emerging information manipulation campaigns from foreign actors". "D/As" are departments and agencies.

## What speaks against a big reading

1. **USAID doesn't call the accurate information false.** It writes that such information "could be misrepresented".
2. **It asks for no removal.** The paragraph is about what a risk test takes into account. It names no post, no person and no news outlet.
3. **The campaigns are foreign ones,** by the words of the trial. In the recommendation before this one, USAID adds that "Political elites can also be co-opted or independently gain disinformation tools".
4. **Ethiopia is the only example,** and the document doesn't say which facts were meant.
5. **The files were chosen.** The administration picked the 459 USAID Files that it published.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved PDF, `--papers FOLDER` finds every quotation on its page; that needs `pdftotext`. [The quotations](tables/the_words.tsv) · [Address, day and file hash](sources.tsv). The print on the card is cut out of the released PDF: the heading and one paragraph of page 1. What stands between them is left out. The yellow is ours.

[The first card](CARD.png) had a shorter title, "skips accurate facts", without the condition "could be misrepresented". This page's address still has those words. [The first card in words](ALT__first_card.txt).
