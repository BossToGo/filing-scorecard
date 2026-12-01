# Question bank

Five likely jury questions and answers per area (SPEC §12, working rule 10). Each owner writes their area; Emma (E) edits the whole.

## A: the SEC and FRED data, missing figures and the overview (Igor)

**1. Where do your company figures come from, and how can a reader check one?**
From the SEC's EDGAR database: the figures each company files in machine-readable form with its annual report (Form
10-K), for five fiscal years. Every figure keeps its source: the label it was filed under (its "tag"), the form, the
accession number (the SEC's reference for one filing), the filing date, the period and the day we downloaded it. The
Sources tab shows one row per figure with all of these, and an open check links to the filing on sec.gov. Example:
Coca-Cola's revenue of USD 47.94 bn for 2025 is the 47,941 million on page 61 of its 10-K, accession
0001628280-26-010047; I checked it on that page myself. Each member read six figures for one of the five companies
from the printed 10-K: all 30 match the app within USD 0.5 million. Before that, we compared each figure of 30
companies with a second route in the same filing (for example earnings per share × shares against net income): 727
comparisons. They found three bugs, all fixed with tests first; the worst was Mastercard's share count, taken from a
2009/2010 cover page and about eight times too low. Any ticker other than our five shows "not fully checked".

**2. What happens when a figure is missing, or a company files it differently?**
A missing figure stays missing: never zero, never guessed. Our shared data shapes refuse a missing value stored as a
number, so the rule is enforced by the code, not only written down. A check that needs the figure shows "not assessed"
with the reason, and the overview shows "n/a" with the reason. Amazon reads "No dividend paid" only because none of
nine dividend tags has a value in any of its five years; with any trace of a dividend, the years stay missing.
Companies also file the same line under different tags, so each line item has a short list of tags tried in order
(Apple stopped using `Revenues` in 2018). If two tags give different values for the same year, the other value is
noted next to the figure on the Sources tab, and a difference above 1% is flagged when the two tags should agree;
nothing is chosen silently. A restated figure uses the latest filing and keeps the original. On 21 November four
reviewer agents audited the project: 1 blocker and 19 major findings (nine of them on screens not built yet). The
blocker was ours: debt counted twice when a company also files its current maturities as short-term borrowings (AMD,
IBM, T-Mobile). We reproduced each data finding on 100 saved companies, wrote a failing test, then fixed it; the five
demo companies' figures did not change. A few findings stay open and are listed in our plan, for example companies
whose recent years were restated after a spin-off but not the older ones (GE); none of the 30 companies we verified is
affected.

**3. Which risk-free rate do you use, and why don't you store it?**
The average of the 10-year US Treasury yield over the last five years, from FRED (the St. Louis Fed's database, series
DGS10), downloaded when the app needs it. An average, so the estimate does not move with one day's yield. Since
#82 the rate enters twice, in the cost of equity and as the long-run growth rate, so the two effects largely offset:
on our test company, 4.0% gives USD 33.02 a share and 5.07% gives USD 32.32, about 2% less (with the method before
#82, the same change cut the estimate by about 14%). On 24 November the live download gave
1,247 daily values with an average of 3.9297%, the same to every digit as a separate script on FRED's public file.
FRED's terms forbid storing its data without written consent (Flo pointed this out), so the live average stays only in
the running app's memory for the day. For the offline demo, without a key or when FRED cannot be reached, the app uses
a saved, dated value from the US Treasury's own daily yields, which are public domain: 3.93% for 24 November 2021 to
20 November 2026, the same 1,247 days, and each day's value equals FRED's. The Valuation tab shows the rate with its
source and period. The limit: a bank is commercial use, which needs FRED's written consent or another source (business
plan, section A).

**4. How do the overview's figures and charts get their numbers, and how did you check them?**
Every number and sentence of the overview is computed in one file, `src/overview.py`, from the same SEC figures as the
checks; the screen code only draws. So each value can be tested without the screen. On `main` since 25 and 26
November: key figures with the change on the year before, a five-year chart of revenue, net income and free cash flow
with a table view, dividend coverage, the balance sheet, filing details and the radar of checks by area. Their
expected values were worked by hand for the test company and Coca-Cola, and I checked them: for example Coca-Cola's
revenue USD 47.94 bn (+1.9% on 2024), free cash flow USD 5.30 bn (+11.7%), and free cash flow covering 60.3% of the
dividends paid. The edge rules are mine: a change from a year at or below zero is "not meaningful", negative free cash
flow shows both amounts and no percentage, and a missing figure is "n/a" with its reason and a gap in the chart. The
new charts, one section per area with the valuation first, were merged on 27 November (pull request #70), so they are
part of the version we present. Their values were worked by hand for the test company, Coca-Cola and McDonald's, and I
checked them with a calculator on 27 November: all match. A separate AI agent also recomputed every chart value for
the five companies and the test company from the raw 10-K entries. It found three small faults (two labels 0.01 off, a
wrong unit in two subtitles, a note that was not true for McDonald's), all fixed with tests.

**5. Why does the app read annual reports, and what do the quarterly reports change?**
*(Status on 29 November, after pull request #82.)*
The checks compare five full fiscal years, so the data layer takes figures only from the 10-K annual reports, and a
yearly figure must cover 350 to 380 days; a nine-month figure is never read as a year. A report filed more than 15
months before the data was read shows "Latest annual report is old" in the header. The cost is that an annual report
can be almost a year old, and one unusual year weighs heavily. Coca-Cola's free cash flow was USD 4.7 bn in 2024 and
USD 5.3 bn in 2025. 2024 was lowered by the USD 6.0 bn IRS tax litigation deposit (2024 10-K, MD&A, p. 54), and 2025
by the final fairlife milestone payment of USD 6.2 bn, paid in March 2025, of which USD 6.1 bn went through operating
cash flow (2025 10-K, MD&A, pp. 47, 53 and 55). The old method started from a three-year average and gave Coca-Cola an
estimate of USD 31.80 at the 25 November price of USD 97.59. So the data layer now also reads the quarterly reports
(10-Q) and gives the last twelve months: the last annual figure + this year's year to date − last year's year to date,
both from the same 10-Q (pull request #72, merged on 27 November). Coca-Cola, twelve months to 2 October 2026:
operating cash flow USD 16,227 m − capital expenditure USD 1,945 m = free cash flow USD 14,282 m. Amazon's 10-Q prints
its own twelve-month totals, and they match the formula to the million; I checked the hand working with a calculator.
A part that cannot be trusted (for example last year's figure restated) makes the figure missing, never zero. Since
pull request #82 (merged on 29 November, as the group decided in issue #71), the valuation starts from these twelve
months' free cash flow, sets long-run growth equal to the risk-free rate, and uses Damodaran's implied equity risk
premium (4.41% on 1 November 2026) instead of the fixed 5%; the checks on past performance, financial health and
dividends still read only the annual reports. Coca-Cola's estimate is now USD 102.05 per share, so the 25 November
price of USD 97.59 is 4.4% below it. Because twelve months can be unusual too, the app says when they differ from the
three-year average by more than 25%: for Coca-Cola, USD 14,282 m is 116.6% above USD 6,594.7 m. Flo recalculated the
method for the test company in his own Excel model (USD 33.02), and the engine gives the same. Amazon gets no
estimate: over the last twelve months it spent USD 215 bn on equipment against USD 168 bn of operating cash flow, so
the app says the model does not fit. Why the group chose this method is Emma's answer in section E.

## B: benchmarks, past performance (P1–P6) and financial health (H1–H6) (Greg)

**1. Where do your industry figures come from, and why should we trust them?**
From Professor Aswath Damodaran's (NYU) US industry datasets, January 2026 edition, which are free and widely used
in teaching and practice. We use 36 figures: six measures (return on equity, operating margin, unlevered beta,
price to earnings, price to book, dividend yield) for the industries of our five companies and for the whole US
market. Each figure is stored with its workbook, sheet, row, column and a checksum of the original file, and a
second member (Flo) re-read a sample of values and the five industry groups in the original files. The app only
reads our small table, never the spreadsheets, and uses no analyst forecasts. The limit: for a real bank product
the data would need a commercial licence (business plan, next steps).

**2. Apple passes "return on equity above its industry" against an industry figure of about 0%. Isn't that too easy?**
Yes, it is a weak bar, and we say so. Damodaran's figure for Apple's industry, Computers/Peripherals, is −0.17%
(McDonald's industry is 0.10%). We show the published figure as it is: we don't raise it to zero or replace it with
another number, because that would be our own choice, not a sourced figure. The app shows the comparison and its
source, so the reader can see how low the bar was. Apple's own return on equity is about 142%.

**3. Why does McDonald's fail several debt and return checks?**
Because its shareholders' equity is negative: USD −1,791 million at the end of 2025 (its 10-K, page 41). A ratio
with negative equity is meaningless, so return on equity (P4), net debt to equity (H3) and the debt trend (H4) fail
with the note "negative equity" and no ratio is shown. This rule is in the SPEC (I decided the debt-trend case, H4,
on 23 November) and is tested on McDonald's real data.

**4. What happens when a figure is missing from the annual report?**
The check shows "not assessed" and the reason. A missing figure is never treated as zero and never guessed.
Example: Apple's interest expense is not in its SEC data for fiscal years 2024 to 2026, so interest cover (H6) is
"not assessed" for Apple. For a company outside our five, there is no industry group, so the seven checks that need
an industry figure or the industry beta are "not assessed" too.

**5. How do you know your calculations are right?**
Five ways. First, the expected results of all 12 checks on a made-up test company were worked out by hand (Simon
for ten of them, I did P4 and P5 myself and compared the rest) and signed off before the code was trusted. Second,
the comparisons use exact fractions, so a value exactly at a limit (like 40% or 5 times) never passes or fails by a
rounding error. Third, in the break-it round I broke each formula on purpose, 28 times (a wrong year, a dropped
term, swapped inputs, a changed comparison), and a test caught every one. Fourth, Flo, from another area, then
tried to break my checks independently; every case he raised is now covered by a test, the 30 benchmark values are
pinned to Damodaran's published tables, and no result changed. Fifth, I checked six of Apple's figures by hand
against its printed 10-K: all six match the app.

**6. Which P/E do V3 and V4 compare the company with?**
With Damodaran's aggregate P/E (January 2026): the total market value of the profitable companies in the industry,
or in the US market without financial companies, divided by their total profit over the last twelve months. That is
26.25 for soft drinks and 28.86 for the market. Until 30 November we used his "Current PE", a plain average of the
companies' own P/Es; small companies with tiny profits pull it up to 60.3 for the market, so "below the market" passed
for every company. Damodaran computes his own sector ratios the aggregate way, and a market P/E near 29 is the figure
investors quote. The one difference we accept: his figure uses the last twelve months, our company P/E the latest
fiscal year. Coca-Cola at USD 97.59 has a P/E of 32.0, above both, so V3 and V4 fail (issue #94).

## C: dividend checks (D1–D6), valuation checks (V1–V6) and the valuation engine (Flo)

**1. Why does the estimate differ from the price, and why does it move with the typed price?**
We start with free cash flow from the last twelve months, which is operating cash flow minus capital expenditure, and
use historical revenue growth to project it. We use public filings and leave analyst forecasts out, so the market price
can reflect expectations our model misses. The years after year 10 account for 66.3% of the synthetic company's
estimated value, so long-term assumptions matter a lot. When you type a higher price, the market value of equity rises
and debt looks smaller relative to equity. That lowers beta and the cost of equity, which brings the estimate up. You
only see that effect when the company has debt and beta is inside the 0.8 to 2.0 range.

**2. Did you fit the model to the result?**
We applied one set of rules across companies, with no company-specific tuning to match the share price. Each change had
a reason of its own. We used the last twelve months for a more current starting point, set long-run growth equal to the
risk-free rate, the highest rate we would defend, and used Damodaran's published equity risk premium of 4.41% as of
1 November 2026, a dated market figure, instead of the course's 5% convention. We had already seen estimates in issue
#71 before the group decided. Under the new rules, Amazon loses its estimate, and we accepted that outcome.

**3. How do you know the engine is right?**
I built my Excel model independently from the formulas in the spec. For the new method, I updated and saved it before
comparing it with the app, and every line compared matched. For the synthetic company, both gave USD 33.02 per share
and USD 62.32 at the 30% growth cap. Coca-Cola matched too. On the old method, we deliberately broke the
implementation 131 ways, the tests caught 119, and we added tests for the other 12; we have not repeated that round on
the new formulas. The Excel comparison checks that the formulas are implemented correctly, while the assumptions still
require judgment.

**4. When is there no estimate?**
If a required figure is missing, the app says "insufficient data" and names the missing figure. A missing figure is
never counted as zero, and a missing twelve-month cash flow is never replaced by an older annual one. For debt,
minority interests and shares, if the latest quarterly report has none, the year-end figure is used, with its own date.
If free cash flow is zero or negative, or the model leaves no positive value for shareholders, it says "not
applicable". Amazon is an example, because its 10-Q shows about USD 215 billion in capital expenditure against
USD 168 billion in operating cash flow over twelve months. We still assess V3 to V5. Forcing an estimate would give a
precise-looking number without a sound basis.

**5. What do the dividend checks say?**
D1 checks whether the company paid a dividend, and D2 checks whether its yield was above the US market yield. D3 checks
for any year-over-year fall in total dividends paid of more than 10% within five years, and D4 checks whether the latest
total was higher than four years earlier. D5 checks whether dividends were below 90% of net income, and D6 checks
whether the latest fiscal year's free cash flow covered them. If the company paid no dividend, D2 to D6 are "not
applicable". The 10% and 90% thresholds reflect the team's judgment and are recorded in the settings. The checks
describe the company's dividend history and give neither a forecast of future payouts nor a buy recommendation.

## D: the solution, user interface and customer experience (Simon)

**1. How did you design the application to make financial analysis accessible to investors without a financial background?**

We designed a simple customer journey with minimal input: the customer selects a company and enters its share price. The application automatically performs the financial analysis and presents the results across four areas using visual charts and plain-English explanations. Customers can access more detailed information if they wish, without having to understand complex financial formulas or read an entire annual report. Our objective is to simplify access to financial information without hiding its complexity or limitations.

**2. Why does the application not provide an overall score or use the term "fair value"?**

An overall score would require assigning subjective weights to different financial criteria and could hide important weaknesses. A company could perform well historically while facing significant financial difficulties today. We therefore present the four areas separately. Similarly, we use the term "estimate" rather than "fair value" because the valuation depends on assumptions and should not be interpreted as the company's objectively correct price. The application provides information, not personalised investment advice.

**3. Could the scorecard give a misleading impression when some checks cannot be assessed?**

Yes, if the results were presented without sufficient context. For example, passing three out of three assessed checks is not equivalent to passing six out of six. This is why we explicitly display both the number of passed checks and the number of assessed checks. We also distinguish between failed, not assessed and not applicable checks using symbols and text rather than colour alone. This allows customers to understand both the results and the completeness of the analysis.

**4. Why did you choose a fully automated application instead of allowing customers to adjust financial assumptions?**

Our target users are retail bank customers rather than professional financial analysts. Allowing them to modify financial figures, growth assumptions or valuation parameters would increase complexity and could produce inconsistent or misleading results. By applying the same documented rules to every company, we ensure that the analysis remains consistent and reproducible. Customers can examine the underlying assumptions and sources without having to configure the model themselves.

**5. Why did you prioritise a one-page scorecard over a more comprehensive financial analysis platform?**

Our application is designed to support customers at a specific moment: before placing a stock order. At that stage, they need a quick and structured overview rather than an exhaustive financial report. We therefore prioritised 24 financial checks, clear visualisations and access to underlying sources. Customers can explore the details when necessary, but the main information remains immediately accessible. The objective is to complement, not replace, a comprehensive investment analysis.

## E: why this method (Emma)

**1. Why did you change the valuation method just before submission?**
Because the old method gave a misleading picture for some companies. It averaged a margin over the past three years,
so one-off payments pulled the estimate down: Coca-Cola paid a USD 6.0 bn tax deposit in 2024 and USD 6.2 bn in 2025
as the final payment for its purchase of fairlife. Starting from the last twelve months shows the company's cash
generation today. We also set long-run growth equal to the risk-free rate instead of 2.5%: that is the usual ceiling,
because no company can grow faster than the economy forever, and we replaced the course's fixed 5% premium with
Damodaran's published, dated 4.41%. The trade-off is that twelve months can also be unusual, and quarterly reports are
not audited. So the app shows a warning when the last twelve months differ from the three-year average by more than
25%. Coca-Cola itself shows this warning: its last twelve months (USD 14,282 million) are 116.6% above the three-year
average (USD 6,594.7 million), because that average still contains the two one-off payments.
