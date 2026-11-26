import { useEffect, useState } from "react";

import {
  Search,
  MapPin,
  ChevronDown,
  ArrowRight,
  TrendingDown,
  Utensils,
  Clock,
  ShieldCheck,
  Menu,
  LoaderCircle,
  ExternalLink,
} from "lucide-react";

import "./App.css";

interface SearchResult {
  restaurant: string;
  locality: string;
  pincode: string;
  food_item: string;
  platform: string;
  platform_item_name: string;
  price: number;
  last_checked: string;
}

interface SearchResponse {
  query: string;
  count: number;
  data_status: string;
  results: SearchResult[];
}
interface Location {
  id: number;
  locality: string;
  pincode: string;
  city: string;
}
function App() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const [error, setError] = useState("");
  const [locations, setLocations] = useState<Location[]>([]);
  const [selectedLocation, setSelectedLocation] = useState("All Chennai");
  useEffect(() => {
  const fetchLocations = async () => {
    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/locations"
      );

      if (!response.ok) {
        throw new Error("Failed to fetch locations");
      }

      const data = await response.json();
      setLocations(data.locations);
    } catch (error) {
      console.error("Location loading failed:", error);
    }
  };

  fetchLocations();
}, []);
  const searchFood = async () => {
    if (!query.trim()) {
      setError("Please enter a food item or restaurant name.");
      return;
    }

    setLoading(true);
    setError("");
    setSearched(true);
    setResults([]);

    try {
      const params = new URLSearchParams();

params.append("q", query);

if (selectedLocation !== "All Chennai") {
  const location = locations.find(
    (item) => item.locality === selectedLocation
  );

  if (location) {
    params.append("pincode", location.pincode);
  }
}

const response = await fetch(
  `http://127.0.0.1:8000/api/search?${params.toString()}`
);

      if (!response.ok) {
        throw new Error("Unable to fetch search results.");
      }

      const data: SearchResponse = await response.json();

      setResults(data.results);
    } catch (err) {
      setError(
        "Could not connect to FoodWise server. Please check whether the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const groupedResults = results.reduce<
    Record<string, SearchResult[]>
  >((groups, item) => {
    const key = `${item.restaurant}-${item.food_item}`;

    if (!groups[key]) {
      groups[key] = [];
    }

    groups[key].push(item);

    return groups;
  }, {});

  return (
    <div className="app">
      <nav className="navbar">
        <div className="logo">
          <div className="logo-icon">
            <Utensils size={22} />
          </div>
          <span>FoodWise</span>
        </div>

        <div className="nav-links">
          <a href="#compare">Compare Prices</a>
          <a href="#how-it-works">How It Works</a>
          <a href="#about">About</a>
        </div>

        <div className="location-selector">
  <MapPin size={17} />

  <select
    value={selectedLocation}
    onChange={(e) => setSelectedLocation(e.target.value)}
  >
    <option value="All Chennai">All Chennai</option>

    {locations.map((location) => (
      <option key={location.id} value={location.locality}>
        {location.locality}
      </option>
    ))}
  </select>

  <ChevronDown size={16} />
</div>

        <button className="mobile-menu">
          <Menu size={22} />
        </button>
      </nav>

      <main>
        <section className="hero">
          <div className="hero-badge">
            <TrendingDown size={15} />
            Smart Food Shopping Starts Here
          </div>

          <h1>
            Your favourite food.
            <br />
            <span>At the best price.</span>
          </h1>

          <p className="hero-description">
            Compare food prices across Swiggy and Zomato.
            Find the better deal before you order.
          </p>

          <div className="search-container">
            <Search size={21} />

            <input
              type="text"
              placeholder="Search restaurants or food..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") searchFood();
              }}
            />

            <button onClick={searchFood} disabled={loading}>
              {loading ? "Searching..." : "Search"}
              {loading ? (
                <LoaderCircle size={17} className="spin" />
              ) : (
                <ArrowRight size={17} />
              )}
            </button>
          </div>

          <div className="location-info">
  <MapPin size={15} />
  Comparing prices in {selectedLocation}
</div>

          {error && <div className="error-message">{error}</div>}
        </section>

        {searched && (
          <section className="results-section" id="compare">
            <div className="results-heading">
              <div>
                <span className="section-label">SEARCH RESULTS</span>
                <h2>Price Comparison</h2>
                <p>
                  {loading
                    ? "Searching our database..."
                    : `${results.length} listings found for "${query}"`}
                </p>
              </div>
            </div>

            {loading && (
              <div className="loading-message">
                <LoaderCircle className="spin" size={25} />
                Finding the best prices...
              </div>
            )}

            {!loading &&
              Object.entries(groupedResults).map(([key, items]) => {
                const sortedItems = [...items].sort(
                  (a, b) => a.price - b.price
                );

                const cheapest = sortedItems[0];

                const prices = items.map((item) => item.price);

                const savings =
                  prices.length > 1
                    ? Math.max(...prices) - Math.min(...prices)
                    : 0;

                return (
                  <div className="result-card" key={key}>
                    <div className="restaurant-info">
                      <div>
                        <h3>{items[0].restaurant}</h3>
                        <p>
                          <MapPin size={14} />
                          {items[0].locality}, Chennai -{" "}
                          {items[0].pincode}
                        </p>
                      </div>

                      <span className="food-name">
                        {items[0].food_item}
                      </span>
                    </div>

                    <div className="price-list">
                      {sortedItems.map((item, index) => {
                        const isCheapest =
                          item.price === cheapest.price;

                        return (
                          <div className="price-row" key={index}>
                            <div>
                              <span
                                className={`platform-name ${
                                  item.platform.toLowerCase()
                                }`}
                              >
                                {item.platform}
                              </span>

                              <p className="platform-item">
                                {item.platform_item_name}
                              </p>
                            </div>

                            <div className="price-details">
                              <strong>₹{item.price.toFixed(2)}</strong>

                              {isCheapest && (
                                <span className="cheapest-badge">
                                  Cheapest
                                </span>
                              )}
                            </div>
                          </div>
                        );
                      })}
                    </div>

                    {savings > 0 && (
                      <div className="savings-banner">
                        <TrendingDown size={19} />

                        <span>
                          You could save{" "}
                          <strong>₹{savings.toFixed(2)}</strong> by choosing{" "}
                          {cheapest.platform}.
                        </span>
                      </div>
                    )}

                    <div className="freshness-info">
                      <Clock size={14} />
                      Sample prices · Last checked:{" "}
                      {new Date(
                        items[0].last_checked
                      ).toLocaleString("en-IN")}
                    </div>
                  </div>
                );
              })}

            {!loading && results.length === 0 && !error && (
              <div className="empty-results">
                <Search size={30} />
                <h3>No results found</h3>
                <p>Try searching for Biryani, Rice or a restaurant.</p>
              </div>
            )}
          </section>
        )}

        <section className="features" id="how-it-works">
          <div className="feature-card">
            <div className="feature-icon">
              <Search size={21} />
            </div>
            <h3>Search once</h3>
            <p>
              Find your favourite food and restaurants in one place.
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">
              <TrendingDown size={21} />
            </div>
            <h3>Compare prices</h3>
            <p>
              Check prices across multiple food delivery platforms.
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">
              <ShieldCheck size={21} />
            </div>
            <h3>Save smarter</h3>
            <p>
              Identify the cheaper option before placing your order.
            </p>
          </div>
        </section>

        <section className="comparison-section">
          <div className="section-heading">
            <div>
              <span className="section-label">
                THE SMARTER WAY TO ORDER
              </span>
              <h2>Why pay more?</h2>
              <p>Compare before you order. Every rupee counts.</p>
            </div>

            <div className="comparison-icon">
              <TrendingDown size={28} />
            </div>
          </div>

          <div className="platform-preview">
            <div className="platform">
              <span className="platform-name swiggy">Swiggy</span>
              <span className="platform-description">
                Compare menu prices
              </span>
            </div>

            <div className="versus">VS</div>

            <div className="platform">
              <span className="platform-name zomato">Zomato</span>
              <span className="platform-description">
                Find better deals
              </span>
            </div>
          </div>

          <div className="sample-notice">
            <Clock size={16} />
            <span>
              Prices currently come from sample data, not live platform
              integration.
            </span>
          </div>
        </section>
      </main>

      <footer id="about">
        <div className="footer-logo">
          <Utensils size={18} />
          FoodWise
        </div>

        <p>
          Making smarter food decisions, one comparison at a time.
        </p>

        <span>© 2026 FoodWise. Built in Chennai.</span>
      </footer>
    </div>
  );
}

export default App;