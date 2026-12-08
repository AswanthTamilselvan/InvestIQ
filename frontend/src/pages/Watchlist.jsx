
import { useState } from "react";
import {
  Star,
  Plus,
  Trash2,
  Search,
  TrendingUp,
  ArrowUpRight,
} from "lucide-react";

function Watchlist({ onResearch }) {
  const [stocks, setStocks] = useState(() => {
    try {
      const saved = localStorage.getItem("investiq_watchlist");
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });

  const [symbol, setSymbol] = useState("");
  const [error, setError] = useState("");

  const saveStocks = (updatedStocks) => {
    setStocks(updatedStocks);

    try {
      localStorage.setItem(
        "investiq_watchlist",
        JSON.stringify(updatedStocks)
      );
    } catch {
      setError("Unable to save the watchlist in this browser.");
    }
  };

  const handleAddStock = (event) => {
    event.preventDefault();

    const normalizedSymbol = symbol.trim().toUpperCase();

    if (!normalizedSymbol) {
      setError("Please enter a stock symbol.");
      return;
    }

    if (!/^[A-Z0-9&.-]+$/.test(normalizedSymbol)) {
      setError("Please enter a valid stock symbol.");
      return;
    }

    if (
      stocks.some(
        (stock) => stock.symbol === normalizedSymbol
      )
    ) {
      setError("This stock is already in your watchlist.");
      return;
    }

    saveStocks([
      ...stocks,
      {
        id: `${Date.now()}-${normalizedSymbol}`,
        symbol: normalizedSymbol,
      },
    ]);

    setSymbol("");
    setError("");
  };

  const handleRemoveStock = (id) => {
    const updatedStocks = stocks.filter(
      (stock) => stock.id !== id
    );

    saveStocks(updatedStocks);
    setError("");
  };

  const handleResearch = (stockSymbol) => {
    if (onResearch) {
      onResearch(stockSymbol);
    }
  };

  return (
    <div className="watchlist-page">
      <section className="watchlist-intro">
        <span className="eyebrow">
          <Star size={15} />
          YOUR PERSONAL STOCK TRACKER
        </span>

        <h1>My Watchlist</h1>

        <p>
          Keep your favourite Indian stocks organised
          and access their financial research quickly.
        </p>
      </section>

      <section className="watchlist-add-panel">
        <div>
          <h2>Add a stock</h2>
          <p>Enter an NSE or BSE symbol supported by InvestIQ.</p>
        </div>

        <form onSubmit={handleAddStock}>
          <div className="watchlist-input">
            <Search size={18} />

            <input
              type="text"
              value={symbol}
              onChange={(event) => {
                setSymbol(event.target.value);
                setError("");
              }}
              placeholder="Example: RELIANCE.NS"
            />
          </div>

          <button type="submit">
            <Plus size={17} />
            Add stock
          </button>
        </form>

        {error && (
          <p className="watchlist-error">{error}</p>
        )}
      </section>

      <section className="watchlist-content">
        <div className="watchlist-section-heading">
          <div>
            <h2>Saved stocks</h2>
            <p>
              {stocks.length}{" "}
              {stocks.length === 1 ? "stock" : "stocks"} saved
            </p>
          </div>

          <div className="watchlist-count">
            <Star size={15} />
            {stocks.length}
          </div>
        </div>

        {stocks.length === 0 ? (
          <div className="watchlist-empty">
            <div className="watchlist-empty-icon">
              <TrendingUp size={28} />
            </div>

            <h3>Your watchlist is empty</h3>

            <p>
              Add your first stock symbol to start
              building your personal watchlist.
            </p>
          </div>
        ) : (
          <div className="watchlist-stock-list">
            {stocks.map((stock) => (
              <div
                className="watchlist-stock-row"
                key={stock.id}
              >
                <div className="watchlist-stock-icon">
                  <TrendingUp size={20} />
                </div>

                <div className="watchlist-stock-info">
                  <strong>{stock.symbol}</strong>
                  <span>Saved stock</span>
                </div>

                <button
                  type="button"
                  className="watchlist-research-button"
                  onClick={() => handleResearch(stock.symbol)}
                >
                  Research
                  <ArrowUpRight size={15} />
                </button>

                <button
                  type="button"
                  className="watchlist-remove-button"
                  onClick={() => handleRemoveStock(stock.id)}
                  aria-label={`Remove ${stock.symbol}`}
                  title="Remove stock"
                >
                  <Trash2 size={17} />
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      <p className="watchlist-disclaimer">
        Your watchlist is saved locally in this browser.
        It is not synced across devices or accounts.
      </p>
    </div>
  );
}

export default Watchlist;
