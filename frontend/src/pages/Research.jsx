
import { useState } from "react";
import {
  Search,
  LoaderCircle,
  Building2,
  ShieldCheck,
  AlertCircle,
  FileText,
  RefreshCw,
} from "lucide-react";

import { researchCompany } from "../services/researchService";

function Research({ initialSymbol = "" }) {
  const [symbol, setSymbol] = useState(initialSymbol);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleResearch = async (event) => {
    if (event) event.preventDefault();

    const normalizedSymbol = symbol.trim().toUpperCase();

    if (!normalizedSymbol) {
      setError("Please enter a valid stock symbol.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await researchCompany(normalizedSymbol);

      if (!response || !response.success) {
        throw new Error(
          response?.message || "Unable to complete company research."
        );
      }

      setResult(response);
    } catch (err) {
      setError(
        err.response?.data?.message ||
        err.message ||
        "Unable to connect to the research service."
      );
    } finally {
      setLoading(false);
    }
  };

  const ratios = result?.financial_ratios || {};

  const ratioLabels = {
    revenue_growth: "Revenue Growth",
    net_profit_margin: "Net Profit Margin",
    operating_profit_margin: "Operating Profit Margin",
    roe: "Return on Equity",
    roce: "Return on Capital Employed",
    debt_to_equity: "Debt to Equity",
    pe_ratio: "P/E Ratio",
  };

  return (
    <div className="research-page">
      <section className="research-intro">
        <span className="eyebrow">
          <Building2 size={15} />
          FUNDAMENTAL COMPANY ANALYSIS
        </span>

        <h1>Stock Research</h1>

        <p>
          Explore company financials, evaluate key ratios and understand
          historical business performance.
        </p>
      </section>

      <section className="research-search-panel">
        <h2>Research a company</h2>

        <p>Enter an NSE or BSE stock symbol supported by your backend.</p>

        <form onSubmit={handleResearch} className="research-form">
          <Search size={19} />

          <input
            type="text"
            value={symbol}
            onChange={(event) => setSymbol(event.target.value)}
            placeholder="Example: RELIANCE.NS"
            disabled={loading}
          />

          <button type="submit" disabled={loading}>
            {loading ? (
              <>
                <LoaderCircle size={17} className="research-spinner" />
                Analysing...
              </>
            ) : (
              <>
                Research company
                <Search size={17} />
              </>
            )}
          </button>
        </form>

        <div className="research-examples">
          <span>Popular symbols:</span>

          {["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS"].map(
            (item) => (
              <button
                key={item}
                type="button"
                disabled={loading}
                onClick={() => setSymbol(item)}
              >
                {item}
              </button>
            )
          )}
        </div>
      </section>

      {loading && (
        <section className="research-message">
          <LoaderCircle size={30} className="research-spinner" />
          <h2>Analysing {symbol.toUpperCase()}</h2>
          <p>
            Collecting company information, financial statements,
            ratios and historical performance. AI interpretation
            will follow.
          </p>
          <span>This process may take some time.</span>
        </section>
      )}

      {error && (
        <section className="research-error">
          <AlertCircle size={21} />
          <div>
            <strong>Research unsuccessful</strong>
            <p>{error}</p>
          </div>
          <button
            type="button"
            onClick={() => setError("")}
            aria-label="Dismiss error"
          >
            ×
          </button>
        </section>
      )}

      {result && (
        <div className="research-results">
          <section className="research-company-card">
            <div className="research-company-icon">
              <Building2 size={25} />
            </div>

            <div className="research-company-info">
              <span>RESEARCH REPORT</span>
              <h2>{result.symbol}</h2>
              <p>{result.data_source}</p>
            </div>

            <div className="validation-badge">
              <ShieldCheck size={16} />
              {result.validation_status || "Not Available"}
            </div>
          </section>

          <section className="section-block">
            <div className="section-heading">
              <div>
                <h2>Financial ratios</h2>
                <p>Structured ratios supplied by your research engine.</p>
              </div>
            </div>

            {Object.keys(ratios).length > 0 ? (
              <div className="research-ratio-grid">
                {Object.entries(ratioLabels)
                  .filter(([key]) => ratios[key] !== undefined)
                  .map(([key, label]) => (
                    <div className="metric-card" key={key}>
                      <div className="metric-top">{label}</div>
                      <h3 className="ratio-value">
                        {String(ratios[key])}
                      </h3>
                    </div>
                  ))}
              </div>
            ) : (
              <p className="research-empty">
                No structured financial ratios were returned.
              </p>
            )}
          </section>

          <section className="research-metadata">
            <div>
              <span>Trading currency</span>
              <strong>{result.trading_currency || "Not Available"}</strong>
            </div>

            <div>
              <span>Financial reporting currency</span>
              <strong>
                {result.financial_reporting_currency || "Not Available"}
              </strong>
            </div>

            <div>
              <span>Data validation</span>
              <strong>{result.validation_status || "Not Available"}</strong>
            </div>

            <div>
              <span>Report generated (UTC)</span>
              <strong>
                {result.retrieved_at_utc
                  ? new Date(result.retrieved_at_utc).toLocaleString("en-IN", {
                      timeZone: "UTC",
                      dateStyle: "medium",
                      timeStyle: "short",
                    })
                  : "Not Available"}
              </strong>
            </div>
          </section>

          <section className="research-report-card">
            <div className="research-report-heading">
              <div>
                <FileText size={20} />
                <h2>AI Financial Research Report</h2>
              </div>

              <button
                type="button"
                onClick={handleResearch}
                disabled={loading}
              >
                <RefreshCw size={15} />
                Refresh
              </button>
            </div>

            <div className="research-report-content">
              {result.report}
            </div>
          </section>

          <p className="research-disclaimer">
            For research and educational purposes only. Financial
            information may be delayed, incomplete or unverified.
            This report is not personalised investment advice.
          </p>
        </div>
      )}
    </div>
  );
}

export default Research;
