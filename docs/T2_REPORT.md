# From Option Prices to Volatility Surfaces

## Task 2: Coordinates and Grid

*Report by Elena Guglielmetto, internship at the Bocconi FinTech Lab (supervisor: Prof. Tebaldi), December 2026.*

*This version contains no WRDS/OptionMetrics data and no result derived from it. The steps on market data were run locally on the licensed data; their results are not included here.*

## About the project

Option markets quote prices, not volatilities. Yet almost every tool used on a trading desk works with the implied volatility surface: a smooth map that tells you the volatility the market implies for every strike and maturity.

The aim of this project is to build the surface ourselves, starting from raw option prices, with the help of Claude Code.

Two principles guide the work:

- The method comes from papers, not from the AI. For each step we first state the financial problem and choose a method from the literature, recording exactly what the paper says (page, equation and a quoted sentence): Claude Code then writes the code and the tests, but it does not pick the method.

- The AI assistant must cite its sources. The project also builds on an assistant that answers questions about the papers. It always gives page and equation and for every number it runs the verified code instead of calculating it by itself. We compared four ways of giving it the papers (direct access, RAG, CAG and KAG) and chose RAG (see Section 11).

## Roadmap

| **Task** | **Questions it answers** |
|:---|:---|
| T0 Literature review | Which papers cover each step, and what exactly do they say? |
| T1 From prices to volatilities | How do we turn each option price into an implied volatility? |
| T2 Coordinates and grid | How should volatilities be organised (strike, moneyness, delta) and moved onto a regular grid? |
| T3 Smile | How do we fit a smooth curve to the volatilities of one maturity (SVI and related models)? |
| T4 Surface | How do we join the smiles across maturities into one coherent surface? |
| T5 No arbitrage | Does the surface imply impossible prices (butterfly or calendar arbitrage), and how do we prevent it? |

Task 2 sits between the raw volatilities of Task 1 and the models of Tasks 3 and 4. It does not fit any model and it does not correct arbitrage: it decides how to describe each option, builds a regular grid from the quotes, and measures what properties that grid has.

## 1. The problem

Task 1 produces one implied volatility per option. But the options quoted change every day: strikes come and go, maturities get shorter, and the index moves. If the index rises by 100 points, the option with strike 6600 is no longer “the same” option as yesterday: it was far from the money and now it is close to it. Raw quotes therefore cannot be compared across days or across maturities, and they do not form a grid.

Task 2 has to answer five questions:

1.  Coordinates: how do we describe the position of an option so that options from different days and maturities become comparable?

2.  The forward: most coordinates are measured relative to the forward price. Which forward do we use: the one published by OptionMetrics, or one we compute ourselves from option prices?

3.  One maturity: how do we fill the gaps between quoted strikes?

4.  Across maturities: how do we obtain a volatility at a maturity that is not quoted?

5.  Consistency: does the resulting grid imply impossible prices (arbitrage)?

The goal is a grid that is:

- Comparable across days and maturities

- Faithful to the quotes without inventing information where there are none

- Honest about what it guarantees and what it does not

## 2. Starting point: what Task 1 provides

Task 1 delivers, for every option in the sample (S&P 500 index options, SPXW, settling at the close, 1–29 August 2025, maturities of 7 to 90 days):

- the strike, the maturity and the time to expiry, measured to the minute;

- the bid, mid and ask prices;

- the forward and discount factor published by OptionMetrics;

- the implied volatility of the out-of-the-money option, with a status code.

Two facts from Task 1 matter for Task 2:

1.  Both options are in the file. For each strike Task 1 computes the volatility only for the out-of-the-money option, but it keeps the prices of the other one too. This means that call–put pairs with the same strike are already available, which is exactly what is needed to compute the forward from option prices. No new data had to be downloaded.

2.  The forward came from OptionMetrics. In Task 1 this was a deliberate choice, to study the numerical inversion in isolation. Code to compute the forward from call and put prices already existed, but it had only been tested on constructed data without bid–ask spreads and had never been used on market data. Task 2 had to decide whether that forward is good enough.

## 3. How we worked

We started from the three papers indicated at the end of Task 1 and read them together with their LaTeX sources, to copy formulas exactly. The papers by Mingone rely on results that they do not prove, so we added two primary sources, to avoid attributing results we had not read:

| **Paper** | **What we take from it** |
|----|----|
| Mingone (2023), *Smiles in delta* | The definition of delta, how to go back from delta to strike, and when a smile can be moved from strike to delta and back without ambiguity |
| Martini and Mingone (2023), *Initial Margin* | A complete practical recipe: the forward from call and put prices, a grid of 17 delta points, linear interpolation in moneyness and in time |
| Mingone (2022), *Global eSSVI* | The definition of calendar arbitrage and how to extend a surface before the first quoted maturity |
| Gatheral and Jacquier (2014) | The condition for the absence of calendar arbitrage, and an arbitrage-free model surface used to build test data |
| Cohen, Reisinger and Wang (2020) | A complete check for arbitrage on a finite set of option prices |

Every sentence quoted in our specification was checked automatically against the text of the PDF, at the page indicated. Results by other authors that these papers only cite (Fukasawa, Roper, Cousot) are used only as stated by the papers above, and we say so.

To compare methods we need to know the right answer, which is never available on market data. We therefore built a synthetic market:

- volatilities come from a model surface proved to be free of arbitrage (SSVI, from Gatheral and Jacquier);

- strikes every 5 points, as for SPX;

- prices rounded to a tick of 0.05, with bid–ask spreads and missing quotes;

- “off-centre” mid prices, where the true price can lie anywhere inside the spread, as in real markets.

Every method was tested on these data before being applied to the real sample.

The real-data steps were run locally on the licensed data.

## 4. Choosing the coordinate

There are four natural ways of describing where an option sits:

| **Coordinate** | **Depends on** | **Problem** |
|----|----|----|
| Strike K | nothing | not comparable across days: the index moves |
| Moneyness K/S (strike over spot) | the spot price | ignores interest rates and dividends, so the same K/S is not the same point at different maturities |
| Log-moneyness k = ln(K/F) (strike over forward) | the forward | none of the above; the quoted range widens with maturity |
| Delta | the forward and the volatility itself | depends on the very smile we are trying to describe |

Our choice: log-moneyness k = ln(K/F). It depends only on the forward, which can be measured from prices, and it is the coordinate in which the theory of arbitrage is written (Gatheral and Jacquier; Cohen, Reisinger and Wang).

The quantity we work with is total variance, w = σ²T, rather than volatility. The reason is a result by Gatheral and Jacquier (2014, Lemma 2.1): a volatility surface is free of calendar arbitrage if and only if, at fixed log-moneyness, total variance never decreases with maturity. Working in total variance makes this condition easy to preserve (Section 7).

Delta is used for the grid, not for the smile. Delta is the market’s favourite coordinate, because quotes are dense in delta at every maturity. But it depends on the volatility: converting a smile from strike to delta and back is unambiguous only under a condition proved by Mingone (2023, Lemma 4.1 and Proposition 4.2), namely that a quantity called d1 decreases as the strike increases. This is a necessary condition for the absence of arbitrage (Fukasawa, as stated by Mingone). We implemented the conversion together with a check of this condition on every maturity, and we use delta only to place the grid points (Section 8), where this dependence does not arise.

Testing the choice in practice. The choice of log-moneyness was first made on theoretical grounds, so we tested it against delta, the coordinate traders use. We removed each quote in turn, predicted it from the other quotes of the same maturity, and compared the prediction with the actual quote.

| **Constructed data, noisy quotes: interpolating the smile in…** | **Typical error** |
|----|----|
| Log-moneyness (total variance, our choice) | 0.000135 |
| Delta (volatility) | 0.000141 |
| Delta (total variance) | 0.000155 |

On exact smiles neither coordinate wins everywhere: delta is slightly more precise on a steep skew, log-moneyness on a flatter smile. On constructed data the differences are small compared with the noise of the quotes. We then ran the same test locally on the market data (`python -m t2_grid compare-coordinates`; results not included in this version) and on that basis we interpolate in log-moneyness, and use delta to place the grid points.

## 5. The forward price

### Why it matters

Log-moneyness, delta and the implied volatility itself all depend on the forward. On constructed data, an error of 1 basis point (0.01%) in the forward moves the at-the-money volatility at 7 days by about 0.09 volatility points. This is far larger than the numerical error of Task 1, which was at the 15th digit. At short maturities the forward is the main source of error.

### Computing the forward from option prices

For European options, put–call parity gives C − P = D·(F − K). Every call–put pair with the same strike therefore gives an estimate of the forward, F = K + (C − P)/D. Martini and Mingone use exactly this, but they do not say how to combine the estimates from different strikes. With bid and ask prices the parity also gives an interval for each strike: buying the call at the ask and selling the put at the bid (and the reverse) shows that the forward must lie between K + (C_bid − P_ask)/D and K + (C_ask − P_bid)/D.

We compared six ways of combining the strikes: the median of the six pairs closest to the money (the Task 1 code), a weighted average, a regression of C − P on K (which also estimates the discount factor), the intersection of the intervals, the point consistent with most intervals, and the intersection after discarding the 5% most extreme bounds on each side.

| **Constructed data, error in basis points (typical / bad case)** | **Median (Task 1)** | **Intersection** | **Intersection without extremes** |
|----|----|----|----|
| Mid prices at the centre of the spread | \< 0.03 | \< 0.03 | \< 0.03 |
| Off-centre mid prices | 0.19 / 0.93 | 0.03 / 0.08 | 0.04 / 0.12 |
| One wrong quote near the money | 0.01 / 0.02 | 1.48 / 1.53 | 0.01 / 0.01 |

The plain intersection is the most precise but a single wrong quote spoils it. We chose the intersection without extremes: it is always among the best methods and it is not affected by a single wrong quote.

### Changing the forward means recomputing the volatilities

The implied volatility depends on the forward. If the forward changes, it is not enough to recompute the coordinate: the volatility must be computed again from the same prices, with the Task 1 engine, and the out-of-the-money option must be chosen again with respect to the new forward. On constructed data, changing only the coordinate leaves an error of 0.0003 in volatility; recomputing removes it entirely.

### The forward on market data

The six methods and the two forwards (OptionMetrics and parity) were compared locally on the licensed data (`python -m t2_grid forward-compare`; results not included in this version). The comparison covered:
- the distance between the two forwards;
- whether each forward lies inside the parity intervals given by bid and ask prices;
- the difference between the implied volatilities of a call and a put at the same strike near the money. If the forward is right, the two should coincide.

The OptionMetrics documentation explains why the two forwards need not agree: their forward "is calculated based on the last closing security price, plus the interest, less projected dividends" (IvyDB US manual, p. 22). It is a model forward, based on the closing index level, interest rates and projected dividends, not on the option prices observed at 15:59.

Decision: we use the forward implied by put–call parity, and recompute all volatilities with it. The OptionMetrics forward remains available in the code for comparison (`--forward given`).

## 6. One maturity: filling the gaps between strikes

Between two quoted strikes the smile has to be filled. We compared four methods: linear interpolation of the volatility (the recipe of Martini and Mingone), linear interpolation of total variance, a monotone spline on prices (their alternative), and a cubic spline on the volatility.

- Dense strikes (every 5 points, as for SPX near the money): all methods are accurate, with errors below 0.00001.

- Sparse strikes: linear interpolation of the volatility and the spline on prices create butterfly arbitrage between the strikes (up to 187 and 346 violations on a constructed smile); linear interpolation of total variance creates none.

- Noisy quotes: the cubic spline amplifies the noise, with errors 40% larger than the linear methods.

We chose linear interpolation of total variance. It is as accurate as the recipe in the paper and introduces less arbitrage. Outside the range of quoted strikes we do not extrapolate: those points are left empty, so that the grid never contains values that were not quoted.

## 7. Across maturities

To obtain a volatility at a maturity that is not quoted (for example 45 days), we take the two nearest quoted maturities and interpolate total variance in a straight line, at fixed log-moneyness. This is the scheme of Martini and Mingone, and it has a guarantee: if the two quoted maturities satisfy the calendar condition of Gatheral and Jacquier (total variance does not decrease with maturity), a straight line between them satisfies it too. The interpolation therefore never adds calendar arbitrage that is not already in the quotes.

Before the first quoted maturity, total variance goes to zero at maturity zero, which means the volatility is kept constant. This matches the extrapolation rule in Mingone (2022).

- After the last quoted maturity, the grid is left empty: there is no data.

On constructed data, the scheme never produced a decrease in total variance, and its error depends on how far apart the quoted maturities are: about 0.00002 in the median with maturities every 7 days, and 0.0006 with maturities 30 days apart. We also tested interpolating volatility instead of total variance, and interpolating at fixed k/√T. Neither guarantees the calendar condition.

## 8. The grid

Grid points in delta. Quotes are dense near the money at short maturities and spread out at long ones. A grid with fixed log-moneyness is therefore largely empty at short maturities. Following Martini and Mingone we place the grid at 17 delta points, from 0.015 to 0.985, converted into log-moneyness with a fixed reference volatility of 0.1. The grid is fixed in delta and widens with maturity in log-moneyness (“triangular”, in the words of the paper). The paper gives only the end points and the number of points: equal spacing is our choice.

Maturities. 7, 14, 30, 45, 60 and 90 calendar days, inside the range of the Task 1 sample.

| **Share of grid points filled (constructed data)** | **7 days** | **30 days** | **90 days** |
|----|----|----|----|
| Delta grid (Martini and Mingone) | 100% | 100% | 100% |
| Fixed log-moneyness from −0.3 to 0.1 | 35% | 76% | 100% |

Reference delta or market delta? The grid points use a reference volatility of 0.1, as in Martini and Mingone, so they are fixed for each maturity. An alternative is to place them at the true market delta, computed with the smile of the day. On constructed data the two choices are equally accurate, but the market-delta points move when volatility changes (by up to 0.065 in log-moneyness for a 20% rise in volatility). The two choices were also compared locally on the market data. We keep the reference delta because its points do not move when volatility changes, so they can be compared from one day to the next.

On market data the grid is built for each trading day. Points beyond the last quoted maturity stay empty, because we do not extrapolate.

## 9. Checking for arbitrage

Finally the grid is turned back into prices and checked for static arbitrage with the complete set of conditions of Cohen, Reisinger and Wang (2020, Proposition 1). The conditions say that prices must fall as the strike rises, but not faster than the strike; that they must be convex; and that they must not fall as the maturity gets longer. If all the conditions hold, the prices are consistent with a probability distribution for every maturity; if one fails, there is an arbitrage. Task 2 measures and reports arbitrage; it does not remove it, which is the purpose of Task 5.

We also check, on every quoted maturity, that d1 and d2 decrease with the strike, the necessary condition of Section 4.

On constructed data, grids built from exact model surfaces show no violation. Grids built from noisy quotes show between 0 and 3 violations each, because the noise of the quotes is carried into the grid. On market data the check was run locally with both forwards (results not included in this version). An inconsistent forward makes calls and puts disagree near the money, so the smile jumps where it switches from puts to calls, and the jump creates butterfly arbitrage.

## 10. Tests on constructed data

- 39 automated tests, all compared against independent references: delta and the delta-to-strike conversion against 40-digit arithmetic; the forward recovered exactly from exact prices by every method; the grid reproduced exactly on a flat surface; the arbitrage check finding violations planted on purpose and none on an arbitrage-free surface. The 2,134 tests of Task 1 are unchanged.

- Eight experiments compare the methods: the forward (Section 5), interpolation in strike (Section 6), interpolation in time (Section 7), grid coverage (Section 8), the full chain from noisy quotes to the grid, the effect of changing the forward, and the comparison between log-moneyness and delta (Sections 4 and 8). On a full noisy chain, the grid volatilities differ from the true ones by 0.00015 in the median.

## 11. The AI assistant

The assistant of Task 1 was extended to the five Task 2 papers:

- a corpus of the papers split into passages with their page numbers;

- a calculation tool for Task 2 (coordinates, strike from delta, forward from parity, grid points), so that the assistant asks the code for numbers instead of computing them;

- the citation check, which verifies that every page exists and every quote appears in the papers.

In Task 1 the chosen architecture was CAG, which passes the full text of the papers to the model. For Task 2 we repeated the same blind evaluation: 25 questions on the Task 2 papers, each with a reference answer checked on the PDF. Four architectures answered them and four independent scorers graded the answers without knowing which architecture had written them.

| **Architecture** | **Score** | **Serious errors** | **Tool results correct** | **Tokens** |
|----|----|----|----|----|
| Direct access to the papers | 1.000 | 0 | 3/3 | 280,000 |
| RAG (keyword search) | 1.000 | 0 | 3/3 | 284,000 |
| CAG (full text) | 0.992 | 0 | 3/3 | 456,000 |
| KAG (knowledge graph) | 0.958 | 0 | 3/3 | 304,000 |

No answer contained a serious error or an invented quote. With these questions the architectures cannot be told apart, because almost all answers obtain the maximum score. RAG reaches the same score as CAG with 38% fewer tokens, so it is the choice for Task 2. Its weak point is minor: in four answers it named the wrong section next to the correct page. KAG is again the weakest, because its search sometimes misses the right section.

## 12. What’s next?

Task 3 will fit a smooth model to each maturity of the grid (SVI and related models) and Task 4 will join them into a surface. They take as input the Task 2 grid built with the forward from parity, together with the quotes of each maturity in log-moneyness. The arbitrage check of Task 2 can be applied to any surface they produce.

Open points:

- The OptionMetrics forward. Why it differs from the forward implied by the options (index level at the close or dividend projections) cannot be established without the index level at 15:59.

- The assistant. Harder questions are needed to tell the architectures apart.

## References

Mingone, A. (2023). *Smiles in delta*. Quantitative Finance 23(12), 1713–1728. arXiv:2209.00406, v1.

Martini, C. and Mingone, A. (2023). *A closed form model-free approximation for the Initial Margin of option portfolios*. arXiv:2306.16346, v1.

Mingone, A. (2022). *No arbitrage global parametrization for the eSSVI volatility surface*. Quantitative Finance 22(12), 2205–2217. arXiv:2204.00312, v1.

Gatheral, J. and Jacquier, A. (2014). *Arbitrage-free SVI volatility surfaces*. Quantitative Finance 14(1), 59–71. arXiv:1204.0646, v4.

Cohen, S. N., Reisinger, C. and Wang, S. (2020). *Detecting and repairing arbitrage in traded option prices*. Applied Mathematical Finance 27(5), 345–373. arXiv:2008.09454, v1.

OptionMetrics (2021). *IvyDB US File and Data Reference Manual*, version 5.0.
