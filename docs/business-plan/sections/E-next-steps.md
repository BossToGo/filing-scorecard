## Next steps

For Filing Scorecard to become a real bank product, several steps are needed.

**The product.** The demo covers five companies; a bank would need a verified list of the stocks its customers actually trade, checked again each year when new annual reports are filed. The tool should also assign each company to its industry group automatically: today this is done by hand for the five demo companies, so for any other company seven checks show "not assessed" (the four that compare with the industry, and the three that need the estimate). Two features planned but not built in the prototype could then be added: short texts on each company's strengths and points to watch, and an export of the figures to Excel.

**A change of method before submission.** On 27 November the team changed how the estimate is calculated (issue #71): it now starts from the last twelve months' free cash flow instead of an average of past years, assumes long-run growth equal to the risk-free rate, and uses Damodaran's published equity risk premium of 4.41% (1 November 2026) instead of 5%. For Coca-Cola, the estimate per share changes as follows:

| Method | Estimate per share (USD) |
|---|---|
| Before: average of past years, 5% premium | 31.80 |
| Last twelve months and new long-run growth, 5% premium | 89.91 |
| Same, with the 4.41% premium (method used now) | 102.05 |

Two one-off payments had lowered Coca-Cola's free cash flow in the years used by the average: a USD 6.0 bn deposit for a tax dispute with the IRS in 2024 (Coca-Cola, 2025, p. 54) and the final fairlife payment of USD 6.2 bn in March 2025, of which USD 6.1 bn went through operating cash flow (Coca-Cola, 2026, pp. 47, 53, 55). The last twelve months no longer include them.

**Integration in the bank.** The tool should use the bank's own share price instead of a price typed by hand. Before customers can use it, the bank needs production hosting, security testing and compliance approval for showing scores next to an order.

**Data rights.** Some free data and the scoring method cannot be used commercially without permission: a commercial rollout would need a data feed licensed for the industry figures shown to customers, FRED's written clearance for the interest rate, and our own documented scoring and valuation method, so that no licensed material is reused (see Business model).

**The pilot.** A pilot with one bank would measure the time needed to integrate and support the tool and collect supplier quotes for the data licences, to test whether the proposed licence of €24,000 a year covers the costs (see Business model). It would also measure how customers use the scorecard (see How the bank changes). The bank could then decide whether to build the tool itself or buy it.

### References

Coca-Cola Company (2025, 20 February). *Annual report on Form 10-K for the fiscal year ended 31 December 2024*. https://www.sec.gov/Archives/edgar/data/21344/000002134425000011/ko-20241231.htm (accessed 29 November 2026; cited as Coca-Cola, 2025).

Coca-Cola Company (2026, 20 February). *Annual report on Form 10-K for the fiscal year ended 31 December 2025*. https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm (accessed 29 November 2026; cited as Coca-Cola, 2026).
