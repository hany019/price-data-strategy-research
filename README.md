# Price data strategy research

Research on simple trading rules, tested on about 4 years of 15-minute price data from 14 markets (Jan 2023 to Nov 2026). The question: does any simple rule hold up when it is tested on data it has not seen?

**Short answer: almost all rules failed out of sample. No rule held up as a reliable edge after costs.** This is a research log of what was tested and what failed. It is not a trading system, and nothing here is financial advice.

## Credit

Models, strategy ideas and part of the code by Hany. Built and tested together with an AI assistant (Claude).

## Method

- Data: 15-minute bars for 14 markets (gold, silver, Bitcoin, oil x2, EUR/USD, GBP/USD, USD/JPY and 6 stock indices), exported from a trading platform.
- Rules were found on the most recent months (Aug to Nov 2026) and then tested on the earlier data they had never seen (Jan 2023 to Aug 2026).
- Costs (spread) are included in the tests.
- Results in later steps are in R, where 1 R is the amount risked on one trade.

## What was tested and what happened

The numbers below come from the script outputs recorded during the work (see Limits).

**Step 2: simple rules on 15-minute prices (`step2_four_years_15min/`)**
- Momentum: 80 tests, 18 profitable, none statistically strong (t > 2), none profitable in all 4 years.
- Mean reversion: 27 of 80 profitable, only 1 profitable in all 4 years.
- Trend breakout: 30 tests on 5 markets, none strong and positive every year.
- Hour of day: 0 of 120 worked.
- Gold, trend rule on 1-hour bars (20/10): 598 trades, 41% winners, +2,227 USD on 0.01 lot over 4 years. Without its best 10 trades it was +66 USD. 31 of 47 months were positive.

**Step 3: one trend rule on 14 markets (`step3_fourteen_markets/`)**
- 7 markets positive and 7 negative. All 14 together: -49.4 R. Only gold (+55.6 R) and DE40 (+44.7 R) were positive in every year.
- Buy trades only: +211.1 R. Sell trades only: -260.5 R. Buy only on the 9 growth markets was +203.7 R, but 2026 was negative (-6.8 R).
- "Chameleon" (pick markets or settings by recent results): best 5 markets of the last 12 months +63.5 R, best 3 of the last 6 months -21.1 R.
- Group support (trade only when related markets agree): when they agreed -118.2 R, when they did not +30.1 R.
- Machine learning model (gradient boosting and logistic regression, trained on 2023 to 2024, tested on 2025 to 2026, one model per market): made money on 6 of 14 markets (boosting) and 5 of 14 (linear). None was statistically strong.
- Take profit: letting trades run +232.1 R, taking profit at 0.25 R -93.8 R. The best 5% of trades made +683.3 R and the other 95% made -451.2 R.
- A model that tries to spot the big winners at entry showed no real skill (the 20% it liked most: +35.6 R, the other 80%: +113.0 R).

**Step 4: tight versus wide exit line (`step4_tight_exit_test/`)**
- Where the idea was found (buy side, 9 growth markets): tight +139.1 R, wide -14.1 R.
- On data the idea never saw (other markets and all sell trades): tight -129.6 R, wide -51.8 R. Tight was better in only 7 of 14 markets.
- The idea did not hold up out of sample.

![Tight versus wide exit line](step4_tight_exit_test/tight_exit_test_4years.png)

## Folders

| Folder | Content |
|---|---|
| `step2_four_years_15min/` | Momentum, mean reversion, breakout and hour-of-day tests, plus the gold test. `oos_g.py` and `fam_g.py` are copies of `oos.py` and `fam.py` made to read the gold file. |
| `step3_fourteen_markets/` | Trend rule on 14 markets, chameleon, group support, the machine learning model, take profit. |
| `step4_tight_exit_test/` | Tight versus wide exit test and its chart. |
| `inline_scripts/` | Code that was run directly in the chat with no file name (gold four-year tests, month-by-month results, buy side versus sell side). |

Python 3, numpy, matplotlib and scikit-learn (`HistGradientBoostingClassifier`, `LogisticRegression`).

## Limits

- The price data files are not included. Scripts read exported CSV files from a `data/` folder and cache them as `.pkl` files, so you need your own exports.
- Some helper code was lost, so the scripts do not all run on their own. An earlier step that used private trade records and code that is lost is not included.
- The result numbers come from the outputs recorded during the work, not from saved log files.
- All tests use one data set from one source, and the out-of-sample periods are small. Ideas that were picked after looking at results (buy side only, tight exit) are especially weak evidence. Treat every result with care.
- The BTC spread in the data was too small to be real, so a cost of 0.05% of price was used for it.
