# Tunisian parliamentary debates, 2014–2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25399909.svg)](https://doi.org/10.5281/zenodo.25399909)

Code (without comments) and derived data for the paper *From Institutions to Infrastructure: A Computational Analysis of Tunisian Parliamentary Debates, 2014–2026*.

The paper analyses the 722 verbatim plenary records published by the Assembly of the Representatives of the People (ARP) from December 2014 to November 2026: 48,212 pages, 151,057 speaker turns and 29.8 million words. It measures what the plenary talks about (a 40-topic NMF model), how sittings are conducted, which bills reach the floor, how much deputies speak about their regions, and the place of the National Council of Regions and Districts in joint budget sittings.

## Source

All records come from the ARP's public archive of deliberations, [archive.arp.tn](https://archive.arp.tn/opac_css/index.php?lvl=categ_see&id=5&main=1). Each record is a PDF shared through `drive.arp.tn`. `data/sessions.csv` lists every record used, with its date, legislature, link and text source (PDF text layer or OCR). Four records could not be downloaded (server error) and are marked `in_corpus = False`.

The raw PDFs and the full turn-level corpus are not in this repository because of their size. They can be rebuilt with the scripts below. The turn-level corpus is on Hugging Face: https://huggingface.co/datasets/akkariexd/tunisian-parliament-debates

## Pipeline

Run the scripts from the repository root, in this order. Intermediate files go to `data/`, figures to `figures/`.

| Step | Script | What it does |
|---|---|---|
| 1 | `scripts/crawl.py` | Crawls the archive's catalogue and writes `data/inventory.json` |
| 2 | `scripts/download.py` | Downloads each record's PDF to `data/pdf/` |
| 3 | `scripts/quality.py` | Flags records whose PDF text layer is unusable |
| 4 | `scripts/extract.py`, `scripts/fixer.py` | Extracts the text layer and repairs reversed Arabic letter pairs (dictionary-based, using `wordfreq`) |
| 5 | `scripts/ocr.py` | OCR with Tesseract 5 (Arabic, 300 dpi) for the 139 records with an unusable text layer |
| 6 | `scripts/build_corpus.py` | Splits records into speaker turns → `data/corpus_turns.jsonl` |
| 7 | `scripts/topics.py 40` | TF-IDF + NMF topic model → `data/nmf_40.pkl` |
| 8 | `scripts/analyze.py 40` | Topic shares by year and legislature |
| 9 | `scripts/robustness.py`, `scripts/deputies_only.py`, `scripts/appendix_bootstrap.py` | Robustness checks (30/50 topics, other seed, dictionary count, deputies only, type of sitting, bootstrap intervals) |
| 10 | `scripts/suspensions.py`, `scripts/procedural.py` | Suspensions of sittings and their reasons; points of order and calls for order |
| 11 | `scripts/laws.py`, `scripts/law_types.py` | Bills listed in each record's table of contents and their classification |
| 12 | `scripts/regional.py`, `scripts/own_region.py` | Governorate and local-unit mentions by deputies; own-constituency matching |
| 13 | `scripts/july25.py` | Word counts before and after 25 July 2021 |
| 14 | `scripts/second_chamber.py` | Joint sittings with the National Council of Regions and Districts |
| 15 | `scripts/figures.py` | Figures 1 and 2 |

`scripts/own_region.py` also needs member lists with constituencies (Arabic Wikipedia for 2014 and 2019, the electoral authority's list for 2023), saved as `data/members_*.json`.

## Topic model

- Documents: speaker turns of at least 60 Arabic words (67,551 turns).
- Text: Arabic letters only, normalised spelling (أ/إ/آ → ا, ة → ه, ى → ي), common prefixes removed (ال, وال, بال, فال, كال, لل, وبال, and a leading و on longer words), a stop-word list of grammar words and procedural formulas in `scripts/topics.py`, tokens of at least 3 letters.
- TF-IDF: sublinear term frequency, `min_df = 30`, `max_df = 0.25`, at most 30,000 terms.
- NMF: 40 topics, `init = "nndsvd"`, `random_state = 0`, `max_iter = 300` (scikit-learn).
- Labels: `data/labels_40.json` gives each topic a label and a group: 25 substantive, 12 procedural, 3 generic. `data/appendix_topics.json` lists the 25 substantive topics with their top terms and shares.
- Shares: each turn's weights over the substantive topics are normalised to sum to one and weighted by the turn's number of words (Section 4.4 of the paper).

## Derived data in this repository

| File | Content |
|---|---|
| `data/sessions.csv` | The 726 catalogue entries, with date, legislature, link and text source |
| `data/labels_40.json` | Topic labels and groups |
| `data/appendix_topics.json` | The 25 substantive topics: top terms and share per legislature |
| `data/share_by_year_40.csv`, `data/share_by_leg_40.csv` | Topic shares by year and by legislature |
| `data/deputies_only.csv` | Family shares on deputies' turns, by type of sitting |
| `data/bootstrap_families.json` | Bootstrap 95% intervals for the two topic families |
| `data/regional_*.csv` | Governorate and local-unit mentions by deputies |
| `data/july25_terms*.csv` | Political vocabulary before and after 25 July 2021 |

## Requirements

Python 3.11 or later, and Tesseract 5 with Arabic data for the OCR step.

```
pip install -r requirements.txt
```

## Citation

Version v1.0 of this repository is archived on Zenodo: https://doi.org/10.5281/zenodo.25399909

## Licence

Code: MIT (see `LICENSE`). The parliamentary records themselves are public records of the Tunisian Assembly; check the archive's terms before redistributing them.
