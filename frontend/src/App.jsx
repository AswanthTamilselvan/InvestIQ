import Watchlist from "./pages/Watchlist";
import Chat from "./pages/Chat";
import Research from "./pages/Research";
import { useState } from "react";
import {
  Activity,
  BarChart3,
  Bell,
  Bot,
  BriefcaseBusiness,
  ChevronDown,
  CircleHelp,
  Command,
  LayoutDashboard,
  Search,
  Settings,
  ShieldCheck,
  Star,
  TrendingUp,
  Wallet,
  Menu,
  X,
  ArrowUpRight,
} from "lucide-react";

import "./App.css";

const navigation = [
  { label: "Dashboard", icon: LayoutDashboard },
  { label: "Stock Research", icon: Search },
  { label: "AI Research Chat", icon: Bot },
  { label: "Watchlist", icon: Star },
];

const watchlist = [
  { symbol: "RELIANCE", name: "Reliance Industries", exchange: "NSE" },
  { symbol: "TCS", name: "Tata Consultancy Services", exchange: "NSE" },
  { symbol: "INFY", name: "Infosys Limited", exchange: "NSE" },
  { symbol: "HDFCBANK", name: "HDFC Bank Limited", exchange: "NSE" },
];

function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [searchSymbol, setSearchSymbol] = useState("");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleSearch = (event) => {
    event.preventDefault();

    const symbol = searchSymbol.trim().toUpperCase();

    if (!symbol) return;

    setSearchSymbol(symbol);
    setActivePage("Stock Research");
    setMobileMenuOpen(false);

    // API integration will be added in the next development step.
    console.log("Selected stock symbol:", symbol);
  };

  const selectPage = (page) => {
    setActivePage(page);
    setMobileMenuOpen(false);
  };

  return (
    <div className="app-shell">
      {mobileMenuOpen && (
        <button
          className="mobile-overlay"
          aria-label="Close navigation"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      <aside className={`sidebar ${mobileMenuOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon">
            <Activity size={23} />
          </div>
          <div>
            <h2>InvestIQ</h2>
            <span>INTELLIGENT INVESTING</span>
          </div>
          <button
            className="mobile-close"
            onClick={() => setMobileMenuOpen(false)}
            aria-label="Close menu"
          >
            <X size={20} />
          </button>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.label}
                className={`nav-item ${
                  activePage === item.label ? "nav-active" : ""
                }`}
                onClick={() => selectPage(item.label)}
              >
                <Icon size={19} />
                <span>{item.label}</span>
                {item.label === "AI Research Chat" && (
                  <span className="new-label">AI</span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-divider" />

        <div className="workspace-label">PREFERENCES</div>

        <nav className="navigation">
          <button
            className={`nav-item ${
              activePage === "Settings" ? "nav-active" : ""
            }`}
            onClick={() => selectPage("Settings")}
          >
            <Settings size={19} />
            <span>Settings</span>
          </button>

          <button
            className={`nav-item ${
              activePage === "Help & Support" ? "nav-active" : ""
            }`}
            onClick={() => selectPage("Help & Support")}
          >
            <CircleHelp size={19} />
            <span>Help & Support</span>
          </button>
        </nav>

        <div className="sidebar-bottom">
          <div className="security-card">
            <ShieldCheck size={20} />
            <div>
              <strong>Research workspace</strong>
              <span>Financial insights in one place</span>
            </div>
          </div>

          <div className="profile">
            <div className="avatar">A</div>
            <div className="profile-info">
              <strong>InvestIQ User</strong>
              <span>Personal workspace</span>
            </div>
            <ChevronDown size={17} />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              onClick={() => setMobileMenuOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={21} />
            </button>

            <div className="breadcrumb">
              <span>Workspace</span>
              <span className="breadcrumb-separator">/</span>
              <strong>{activePage}</strong>
            </div>
          </div>

          <div className="topbar-actions">
            <div className="system-status">
              <span className="status-dot" />
              System ready
            </div>

            <button className="icon-button" aria-label="Notifications">
              <Bell size={19} />
              <span className="notification-dot" />
            </button>

            <div className="topbar-avatar">A</div>
          </div>
        </header>

        <div className="page-container">
          {activePage === "Dashboard" ? (
            <>
              <section className="welcome-section">
                <div>
                  <div className="eyebrow">
                    <Command size={14} />
                    YOUR FINANCIAL RESEARCH WORKSPACE
                  </div>

                  <h1>
                    Welcome to <span>InvestIQ.</span>
                  </h1>

                  <p>
                    Research smarter. Understand businesses. Make informed
                    investment decisions.
                  </p>
                </div>

                <div className="date-label">
                  <Activity size={16} />
                  NSE & BSE research
                </div>
              </section>

              <section className="search-panel">
                <div className="search-heading">
                  <div>
                    <h3>Explore a company</h3>
                    <p>
                      Start your financial research with an NSE or BSE stock
                      symbol.
                    </p>
                  </div>
                  <div className="search-icon">
                    <Search size={21} />
                  </div>
                </div>

                <form className="stock-search" onSubmit={handleSearch}>
                  <Search size={20} />
                  <input
                    type="text"
                    placeholder="Enter stock symbol, e.g. RELIANCE.NS"
                    value={searchSymbol}
                    onChange={(event) => setSearchSymbol(event.target.value)}
                  />
                  <button type="submit">
                    Research company
                    <ArrowUpRight size={17} />
                  </button>
                </form>

                <div className="search-hint">
                  <span>Popular symbols</span>
                  {["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS"].map(
                    (symbol) => (
                      <button
                        key={symbol}
                        onClick={() => setSearchSymbol(symbol)}
                        type="button"
                      >
                        {symbol}
                      </button>
                    )
                  )}
                </div>
              </section>

              <section className="section-block">
                <div className="section-heading">
                  <div>
                    <h2>Market overview</h2>
                    <p>Your market snapshot will appear here.</p>
                  </div>
                  <span className="data-label">LIVE DATA NOT CONNECTED</span>
                </div>

                <div className="metrics-grid">
                  <div className="metric-card">
                    <div className="metric-top">
                      <span>NIFTY 50</span>
                      <TrendingUp size={18} />
                    </div>
                    <h3>--</h3>
                    <span className="metric-note">
                      Waiting for market data
                    </span>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>SENSEX</span>
                      <BarChart3 size={18} />
                    </div>
                    <h3>--</h3>
                    <span className="metric-note">
                      Waiting for market data
                    </span>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>NIFTY BANK</span>
                      <Wallet size={18} />
                    </div>
                    <h3>--</h3>
                    <span className="metric-note">
                      Waiting for market data
                    </span>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>RESEARCH STATUS</span>
                      <Activity size={18} />
                    </div>
                    <h3 className="status-value">Ready</h3>
                    <span className="metric-note">
                      Research engine available
                    </span>
                  </div>
                </div>
              </section>

              <section className="section-block">
                <div className="section-heading">
                  <div>
                    <h2>Your watchlist</h2>
                    <p>Quick access to companies you may want to research.</p>
                  </div>
                  <button
                    className="text-button"
                    onClick={() => selectPage("Watchlist")}
                  >
                    View watchlist <ArrowUpRight size={16} />
                  </button>
                </div>

                <div className="table-card">
                  <div className="watchlist-header">
                    <span>COMPANY</span>
                    <span>EXCHANGE</span>
                    <span>PRICE</span>
                    <span>CHANGE</span>
                    <span>RESEARCH</span>
                  </div>

                  {watchlist.map((stock) => (
                    <div className="watchlist-row" key={stock.symbol}>
                      <div className="company-cell">
                        <div className="company-icon">
                          {stock.symbol.slice(0, 1)}
                        </div>
                        <div>
                          <strong>{stock.symbol}</strong>
                          <span>{stock.name}</span>
                        </div>
                      </div>

                      <span className="exchange-tag">{stock.exchange}</span>
                      <span className="placeholder-value">--</span>
                      <span className="placeholder-value">--</span>
                      <button
                        className="row-action"
                        onClick={() => {
                          setSearchSymbol(`${stock.symbol}.NS`);
                          selectPage("Stock Research");
                        }}
                      >
                        Research <ArrowUpRight size={14} />
                      </button>
                    </div>
                  ))}
                </div>
                <p className="table-disclaimer">
                  Watchlist entries are starter examples. Prices and percentage
                  changes are not connected to a live market feed.
                </p>
              </section>

              <section className="bottom-grid">
                <div className="feature-card">
                  <div className="feature-icon">
                    <Bot size={22} />
                  </div>
                  <div>
                    <span className="feature-kicker">AI-POWERED ASSISTANT</span>
                    <h3>Meet your research assistant</h3>
                    <p>
                      Ask questions about financial ratios, company
                      performance and business risks.
                    </p>
                    <button
                      className="feature-link"
                      onClick={() => selectPage("AI Research Chat")}
                    >
                      Open AI chat <ArrowUpRight size={16} />
                    </button>
                  </div>
                </div>

                <div className="feature-card">
                  <div className="feature-icon feature-icon-blue">
                    <BriefcaseBusiness size={22} />
                  </div>
                  <div>
                    <span className="feature-kicker">FUNDAMENTAL ANALYSIS</span>
                    <h3>Understand the numbers</h3>
                    <p>
                      Explore financial statements, ratios and historical
                      company performance.
                    </p>
                    <button
                      className="feature-link"
                      onClick={() => selectPage("Stock Research")}
                    >
                      Start researching <ArrowUpRight size={16} />
                    </button>
                  </div>
                </div>
              </section>
            </>
          ) : activePage === "Stock Research" ? (
            <Research
              initialSymbol={searchSymbol}
              key={searchSymbol}
            />
          ) : activePage === "AI Research Chat" ? (
            <Chat />
          ) : activePage === "Watchlist" ? (
            <Watchlist
              onResearch={(symbol) => {
                setSearchSymbol(symbol);
                setActivePage("Stock Research");
              }}
            />
          ) : (
            <section className="coming-soon">
              <div className="coming-icon">
                {activePage === "AI Research Chat" ? (
                  <Bot size={30} />
                ) : activePage === "Stock Research" ? (
                  <Search size={30} />
                ) : activePage === "Watchlist" ? (
                  <Star size={30} />
                ) : (
                  <Settings size={30} />
                )}
              </div>
              <span className="eyebrow">INVESTIQ WORKSPACE</span>
              <h1>{activePage}</h1>
              <p>
                This section will be implemented in the upcoming frontend
                development steps.
              </p>
              <button
                className="primary-button"
                onClick={() => selectPage("Dashboard")}
              >
                <LayoutDashboard size={17} />
                Back to dashboard
              </button>
            </section>
          )}

          <footer className="footer">
            <span>InvestIQ · Intelligent financial research</span>
            <span>For research and educational purposes</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;
