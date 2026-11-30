## The solution

Filing Scorecard is a financial decision-support tool designed to help retail investors better understand a US-listed company before placing a stock order. By transforming complex financial statements into a clear, interactive and transparent one-page scorecard, the solution makes fundamental financial analysis accessible without requiring advanced financial expertise.

The customer selects one of five demonstration companies (Coca-Cola, Apple, Nvidia, McDonald's and Amazon) or enters another US stock ticker, provides the share price and clicks **Show scorecard**. The application automatically retrieves financial data from the SEC's EDGAR database in live mode or reads previously saved SEC data in demo mode, and applies predefined analytical rules. No manual adjustment of financial statement data is required, ensuring a consistent assessment.

![Coca-Cola valuation overview](../../images/D1-valuation-ko.png)

*Figure 1. Coca-Cola's estimated value per share compared with the share price entered by the customer. Screenshot of the prototype, 30 November 2026.*

### One page, four questions

The scorecard provides a structured assessment of the company through 24 checks across four key financial areas:

- **Past performance:** Has the company demonstrated strong financial performance over time?
- **Financial health:** Is the company financially sound?
- **Dividend:** Is the company's dividend sustainable?
- **Valuation:** How does the current share price compare with the company's financial fundamentals and estimated value?

The application first presents the estimated value per share alongside the price entered by the customer. A radar chart, financial graphs and individual check results then provide a visual overview of the company's fundamentals.

![Coca-Cola financial scorecard](../../images/D2-radar-ko.png)

*Figure 2. Assessment of Coca-Cola across the four financial areas, showing the proportion of assessed checks passed. Screenshot of the prototype, 30 November 2026.*

Each check is classified as passed, failed, not assessed or not applicable. Only assessable checks contribute to the results, preventing missing information from being counted as failed checks. The application deliberately avoids providing an overall stock rating or investment recommendation, allowing customers to form their own conclusions.

### Transparency and traceability

A key differentiating feature of Filing Scorecard is its ability to explain and trace its financial analysis back to its original sources.

Each check provides a plain-English explanation supported by the company's financial figures. For example: “On 31 December 2025, short-term assets were USD 31,044 million, above short-term liabilities of USD 21,281 million.”

Customers can expand each check to access the underlying calculation rule, financial data, reporting periods and direct links to the relevant SEC filings.

![Expanded financial health check and SEC source](../../images/D3-open-check-sources.png)

*Figure 3. An expanded financial health check showing the rule, underlying figures, reporting periods, data type and direct link to the SEC filing. Screenshot of the prototype, 30 November 2026.*

The valuation is based on a discounted cash flow approach using free cash flow over the last twelve months, projected over a ten-year period and discounted at the cost of equity. The methodology combines company financial data with publicly available market and industry inputs, including Damodaran's datasets.

The application uses no artificial intelligence when it runs and no analyst forecasts: its results come from deterministic financial rules.

The Sources tab provides a detailed record of the underlying data, including SEC tags, filing references and the distinction between reported figures, derived figures and assumptions.
