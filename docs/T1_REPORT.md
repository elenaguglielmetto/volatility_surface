# From Option Prices to Volatility Surfaces

## Task 1: Implied Volatility Inversion

*Report by Elena Guglielmetto, internship at the Bocconi FinTech Lab (supervisor: Prof. Tebaldi), November 2026. This version contains no WRDS/OptionMetrics data and no result derived from it.*

## About the project

Option markets quote prices, not volatilities. Yet almost every tool used on a trading desk works with the implied volatility surface: a smooth map that tells you the volatility the market implies for every strike and maturity.

The aim of this project is to build the surface ourselves, starting from raw option prices, with the help of Claude Code.

Two principles guide the work:

- The method comes from papers, not from the AI. For each step we first state the financial problem and choose a method from the literature, recording exactly what the paper says (page, equation and a quoted sentence): Claude Code then writes the code and the tests, but it does not pick the method.

- The AI assistant must cite its sources. The project also builds on an assistant that answers questions about the papers. It always gives page and equation and for every number it runs the verified code instead of calculating it by itself. We compare three ways of giving it the papers (RAG, CAG and KAG, see Section 11).

## Roadmap

| **Task** | **Questions it answers** |
|:---|:---|
| T0 Literature review | Which papers cover each step, and what exactly do they say? |
| T1 From prices to volatilities | How do we turn each option price into an implied volatility? |
| T2 Coordinates and grid | How should volatilities be organised (strike, moneyness, delta) and moved onto a regular grid? |
| T3 Smile | How do we fit a smooth curve to the volatilities of one maturity (SVI and related models)? |
| T4 Surface | How do we join the smiles across maturities into one coherent surface? |
| T5 No arbitrage | Does the surface imply impossible prices (butterfly or calendar arbitrage), and how do we prevent it? |

Every step after task 1 takes implied volatilities as its input. If the inversion is slow, the surface cannot be rebuilt often; if it is silently wrong in a corner of the market, every smile, surface and risk number built on top inherits the error. Task 1 is therefore the foundation: it must be fast, accurate to the last digit where possible, and honest when it cannot deliver.

## 1. The problem

The Black and Scholes formula gives the price of an option from its volatility. We need the opposite: given the market price, find the volatility. There is no closed-form solution, so the answer has to be found numerically.

The goal is a method that is:

- Fast because a surface needs millions of inversions

- Accurate in difficult cases

- Never silently wrong: if something fails it must be flagged

## 2. The methods we compared

| **Method** | **Idea** | **Implementation used** | **Why it is in the comparison** |
|:---|:---|:---|:---|
| ThiopheneIV (Le Floc'h, 2026) | Start from a guess that is always below the solution, then take 3 steps that climb towards it without overshooting | Written from the paper | The method under study |
| Newton | Correct the guess using vega | Following Choi, Huh and Su (2024): log-price objective, same initial guess | The classic, most widely used method |
| Brent | Shrink an interval that contains the solution | SciPy brentq, with our own initial interval and stopping rule | Robust baseline guaranteed to converge within a valid bracket |
| Let’s be rational (Jäckel, 2015) | A very accurate first guess, then very few steps | Jäckel's original C++ code, 2024 revision (the version cited by Le Floc'h) | The paper's own benchmark |

On paper, ThiopheneIV has attractive properties: it cannot diverge, the sign of its error is always known and its cost is fixed at three steps in exact arithmetic.

## 3. How we worked

Before writing any code, every formula of ThiopheneIV was transcribed into a specification together with its page, its equation number and a sentence copied word for word from the paper. A small script checks that each quoted sentence really appears in the paper, so the specification cannot drift away from the source.

ThiopheneIV relies on two SciPy functions, ndtri and erfcx, which we checked against a 40-digit calculation. ndtri is accurate to the last digit. SciPy’s erfcx (Johnson’s algorithm) is slightly less precise, and near the money its error is amplified, although it stays below 2·10⁻¹³ in typical cases. As Le Floc’h (2026, Appendix D) shows, this matters only without the polish step; with the polish, the choice of erfcx makes almost no difference. We kept SciPy’s version and recorded this as a declared provisional choice which could be replaced by a more accurate version if needed.

Finally, the version of ThiopheneIV that follows the paper literally is kept separate from the engine used on market data. This makes it possible to tell what the paper achieves on its own from what our engineering additions contribute.

## 4. ThiopheneIV

The method works in five moves:

1.  Remove discounting

2.  Use the out of the money option: by put–call parity, calls and puts share the same implied volatility and the out-of-the-money one is pure time value so no digits are lost subtracting the intrinsic value.

3.  Reduce the problem to two numbers: log-moneyness and the price as a fraction of the forward.

4.  Make an initial guess using a lower bound from Choi, Huh and Su (2024) built to always lie below the solution.

5.  Take three correction steps: close to the solution the error is roughly cubed at each step.

An example: take a call with forward 6400, strike 6600, 30 days to expiry and a price of 25. The relative error of the guess goes from 32% to 3%, then to 0.002% and after the third step only the last two or three digits are wrong. The polish then fixes those too. The implied volatility is 12.4583%.

The volatility can be reproduced in the project’s local interface (below):

![Local interface, report example (1/2)](img/ui_example_6400_6600_part1.png)
![Local interface, report example (2/2)](img/ui_example_6400_6600_part2.png)

The paper works in exact arithmetic, while a computer keeps only about 16 significant digits. We therefore made a few purely numerical additions, without changing the method:

- some formulas were rewritten in forms that are mathematically identical but lose fewer digits;

- where the paper leaves a threshold unspecified, we set an explicit value;

- safeguards stop the iteration if the price cannot be computed or if a step goes wrong. In our tests they never had to intervene.

Each addition is documented and justified. With them, the code reproduces the numerical examples published in the paper.

## 5. A limitation and how the paper fixes it

Testing revealed that after the three steps the result is not always exact to the last digit meaning that the last two or three of its roughly sixteen significant digits can be wrong. There are two causes:

1.  Moderately out of the money options with the strike about one standard deviation from the forward. Here the initial guess starts about 30% too low and three steps are not enough even in exact arithmetic.

2.  Near the money options with small prices where the price formula loses digits by subtracting two almost equal numbers.

A fourth step does not solve the problem and it often makes things worse. The fix comes from the paper itself. Le Floc'h proposes a variant, ThiopheneIV+ (Section 3.4 and Appendix C), that adds one final Newton step in which the price is computed with Jäckel's formula, designed not to lose digits. We call this step the polish. Following the paper, it is applied only when the price is at most half the forward. As an extra safety rule of our own, it is accepted only if it reproduces the price better than before, so it can never make the result worse.

The effect is large. On the paper's test grids the worst-case error drops from 786 to 17 ulp.

## 6. How we decided what correct means

| **Criterion** | **Definition** | **Used on** | **What it shows** |
|----|----|----|----|
| C1, strict | error≤ 16 × machine precision × condition number (when above 1) | All cases: constructed cases and real data (against the exact inverse computed with 40 digit arithmetic) | The code reaches the last digit that can be reached |
| C2, practical | Error ≤ 10⁻¹⁰ in volatility | All cases: constructed cases and real data (against the exact inverse computed with 40 digit arithmetic) | The result is good enough for any practical use |
| Bid-ask | The volatility lies between the volatility of the bid and that of the ask | Real market data | Any difference is smaller than the market's own uncertainty |

The condition number measures how much the problem itself magnifies a tiny error in the price. A fixed tolerance would reject even a perfect method in the delicate cases, so C1 scales with it, following the principle in Jäckel (2015) that attainable accuracy depends on conditioning.

The bid–ask check does not measure numerical accuracy: the bid–ask spread is far wider than any numerical error. Its purpose is different. Because we use the same forward and rates as OptionMetrics, it confirms that our conventions are consistent with theirs.

## 7. The engine

For each option the engine:

1.  Checks the input (a price below intrinsic value, a bid above the ask and so on). If the quote is impossible, it does not compute and returns a code explaining why;

2.  computes the volatility with ThiopheneIV;

3.  applies the polish, only if it improves the result;

4.  checks backwards, plugging the volatility into the formula to see whether it gives back the price;

5.  if the check fails, falls back on Let's Be Rational, then on Brent;

6.  returns the volatility together with a status code.

## 8. An extreme corner: the microscopic case

When the strike is practically equal to the forward and the price is almost zero (for an at-the-money option, a few milliseconds before expiry), the standard computations lose accuracy. In this region the Black model is almost indistinguishable from the Bachelier model, and the paper switches to formulas taken from an earlier work, Le Floc'h (2016), *Fast and Accurate Analytic Basis Point Volatility*.

That earlier paper prints its coefficients twice, with different values. We used the version given in the text, the only one that reproduces the 2026 paper's example. With maturities of 7 to 90 days this case never occurs in real data, as expected. It is implemented for fidelity to the paper and so that the engine is safe if such a case ever arrives.

## 9. Benchmark on constructed cases

To measure accuracy you need to know the right answer. We therefore built test cases backwards. We choose a volatility and compute the option price with 40-digit arithmetic (the mpmath library), then round the price to standard double precision, which is what a real price would look like. For this rounded price we compute the exact implied volatility, again with 40 digits; this is the reference, because rounding slightly changes the price. Each method then inverts the rounded price, and its result is compared with the reference.

The benchmark contains 77,564 cases. They include the paper's own test grids, rebuilt from their description (one only partially, because the paper does not describe it in full), plus extreme cases we added: very far from the money, exactly at the money, very short maturities, tiny prices and microscopic cases. Our errors are of the same order as the paper's Table 4, and on the largest grid we count 51,323 cases against the paper's 51,321.

| **Method** | **Share of cases passing C1** |
|:---|:---|
| Engine | 100% in every group |
| ThiopheneIV with polish | 100% in every group |
| Let's Be Rational | 100% on the paper's grids; 1 failure out of 77,564 (a price of about 10⁻³⁰⁸, at the limit of what a computer can represent) |
| ThiopheneIV without polish | Good in general, but 18% in the near-the-money group |
| Newton and Brent | 97–99% on the large grids, 21–36% near the money |

Timings are not comparable with the paper, which uses Java. Let's Be Rational runs as compiled C++ (about 1 µs per call), while the others are in Python: Newton about 6 µs, ThiopheneIV about 13 µs (15 µs with polish), the full engine about 18 µs and Brent about 24 µs.

## 10. Real market data

### 10.1 The sample

The pipeline reads OptionMetrics IvyDB US exports from WRDS. Its research configuration covers S&P 500 index options from 1 to 29 August 2025, with the following choices.

| **Choice** | **Reason** |
|----|----|
| Only SPXW options settling at the close (PM, 16:00) | Standard monthly options settle at 9:30 on a different price, so the same strike can show a different forward and volatility for purely contractual reasons. SPXW options expire almost every day and are the most traded. |
| Maturities of 7 to 90 days | Below one week, uncertainty about the exact expiry time and the bid–ask spread dominate; beyond three months SPXW options trade less. This is a choice about the sample, not a limitation of the method. |
| Only the out-of-the-money option at each strike | Puts below the forward, calls above: their price is pure time value and errors are amplified less. This is consistent with the paper. |
| Volatilities also for bid and ask | They give the range of volatilities compatible with the market. |

### 10.2 Inputs and conventions

- Forward: we used the forward published by OptionMetrics, matched by date, expiry and settlement type. This keeps the inversion problem separate from the problem of estimating the forward, and makes our volatilities directly comparable with theirs. Code to estimate the forward from put–call parity already exists and is tested on synthetic data.

- Discounting: linear interpolation of the continuously compounded rate between the available maturities, as described in the OptionMetrics manual (pp. 23 and 33), with no extrapolation beyond the last point.

- Time to expiry: measured to the minute, from 15:59 ET (when quotes are taken) to 16:00 on the expiry date, on a 365-day year.

## 11. The AI assistant

The assistant answers questions about the Task 1 papers, always citing page and equation. When a question needs a number, it calls the Task 1 engine as a tool instead of computing on its own, and a verifier checks that every page and quote it cites really exists in the papers.

A key design question is how to give the papers to the language model. We compared three approaches:

| **Architecture** | **How it works** |
|:---|:---|
| RAG | Searches the papers for the most relevant paragraphs and passes only those |
| CAG | Always passes the full text of the task’s papers |
| KAG | Uses a map of linked concepts (a knowledge graph) |

Each was tested on 27 questions with reference answers, scored blind. We also ran a "direct" agent that reads the PDFs itself, which is too slow and costly for everyday use:

| **Architecture** | **Score (out of 1)** |
|:-----------------|:---------------------|
| Direct agent     | 0.977                |
| CAG              | 0.956                |
| RAG              | 0.936                |
| KAG              | 0.873                |

CAG was chosen as the default. It came closest to the direct agent, used about 25% fewer resources and quoted the papers more faithfully than RAG. The result should be read with care, though. With only 27 questions, CAG, RAG and the direct agent cannot be told apart statistically.

The choice is also specific to Task 1. CAG wins here because there are only a few papers and their full text fits in the model. As later tasks add more papers, RAG (or KAG, for questions that link many concepts) may well become the better option, so the comparison will be repeated for each task.

## 12. What’s next?

Task 2. Market quotes are scattered: strikes and maturities change every day, so they cannot be compared directly. Task 2 will choose a common coordinate (moneyness, log-moneyness or delta) and interpolate the volatilities onto a regular grid, within and across maturities. The main references are Mingone (2023), Martini and Mingone (2023) and Mingone (2022). This grid will be the input for the smiles and the surface in Tasks 3 and 4.

## References

Le Floc'h, F. (2026). *Faster Monotone Implied Volatility Solver* (ThiopheneIV). arXiv:2605.22427, v3.

Choi, J., Huh, J. and Su, N. (2024). *Tighter "uniform bounds for Black–Scholes implied volatility" and the applications to root-finding.* Operations Research Letters 57, 107189. arXiv:2302.08758, v2.

Jäckel, P. (2015). *Let's Be Rational.* Wilmott Magazine 2015(75), 40–53.

Le Floc'h, F. (2016). *Fast and Accurate Analytic Basis Point Volatility.* SSRN working paper 2420757, v3.1.

Brent, R. P. (1973). *Algorithms for Minimization without Derivatives.* Prentice-Hall.

Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. *Nature Methods* 17, 261–272.

OptionMetrics (2021). *IvyDB US File and Data Reference Manual*, version 5.0.

Mingone, A. (2023). Smiles in delta. Quantitative Finance 23(12), 1713–1728. arXiv:2209.00406, v1.

Martini, C. and Mingone, A. (2023). A closed form model-free approximation for the Initial Margin of option portfolios. arXiv:2306.16346, v1.

Mingone, A. (2022). No arbitrage global parametrization for the eSSVI volatility surface. Quantitative Finance 22(12), 2205–2217. arXiv:2204.00312, v1.
