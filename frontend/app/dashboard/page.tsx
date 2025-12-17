"use client";

import { useEffect, useMemo, useState } from "react";
import MarketCard from "../../components/MarketCard";
import { fetchMarkets } from "../../lib/api";
import { Market } from "../../types/api";

export default function Dashboard() {
  const [markets, setMarkets] = useState<Market[]>([]);
  const [minEsg, setMinEsg] = useState<number>(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMarkets()
      .then(setMarkets)
      .finally(() => setLoading(false));
  }, []);

  const filtered = useMemo(
    () => markets.filter((m) => (m.overall_esg_score || 0) >= minEsg),
    [markets, minEsg]
  );

  return (
    <div style={{ marginTop: "1.5rem" }}>
      <div className="card" style={{ marginBottom: "1rem" }}>
        <h2>Markets</h2>
        <p style={{ color: "#9eb3c2" }}>
          Prices come from an internal LMSR-style engine. All credits are demo tokens.
        </p>
        <label>Filter by minimum ESG score</label>
        <input
          type="number"
          min={0}
          max={100}
          value={minEsg}
          onChange={(e) => setMinEsg(Number(e.target.value))}
        />
      </div>
      {loading && <p>Loading markets...</p>}
      {!loading && filtered.map((m) => <MarketCard key={m.id} market={m} />)}
      {!loading && filtered.length === 0 && <p>No markets match the ESG filter.</p>}
    </div>
  );
}
