"use client";

import { useEffect, useState } from "react";
import { createMarket, fetchMarkets, resolveMarket } from "../../lib/api";
import { Market } from "../../types/api";

export default function Admin() {
  const [markets, setMarkets] = useState<Market[]>([]);
  const [form, setForm] = useState({
    question: "",
    description: "",
    category: "",
    close_time: "",
    liquidity: 12,
  });
  const [status, setStatus] = useState<string | null>(null);

  const load = async () => {
    const m = await fetchMarkets();
    setMarkets(m);
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    try {
      await createMarket(form);
      setStatus("Market created");
      setForm({ question: "", description: "", category: "", close_time: "", liquidity: 12 });
      load();
    } catch (err: any) {
      setStatus(err.message);
    }
  };

  const handleResolve = async (marketId: number, outcome: "yes" | "no") => {
    await resolveMarket(String(marketId), outcome);
    setStatus(`Resolved market ${marketId} to ${outcome.toUpperCase()}`);
    load();
  };

  return (
    <div style={{ marginTop: "1.5rem", display: "grid", gap: "1rem" }}>
      <div className="card">
        <h2>Admin Controls</h2>
        <p style={{ color: "#9eb3c2" }}>
          For classroom demos: create, resolve, and trigger payouts. No real funds.
        </p>
        {status && <p>{status}</p>}
        <form onSubmit={handleCreate} style={{ display: "grid", gap: "0.5rem" }}>
          <input
            placeholder="Question"
            value={form.question}
            onChange={(e) => setForm({ ...form, question: e.target.value })}
            required
          />
          <input
            placeholder="Description"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            required
          />
          <input
            placeholder="Category"
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value })}
            required
          />
          <label>Close time (ISO)</label>
          <input
            type="datetime-local"
            value={form.close_time}
            onChange={(e) => setForm({ ...form, close_time: e.target.value })}
            required
          />
          <label>Liquidity (bonding parameter)</label>
          <input
            type="number"
            value={form.liquidity}
            onChange={(e) => setForm({ ...form, liquidity: Number(e.target.value) })}
          />
          <button className="button" type="submit">
            Create Market
          </button>
        </form>
      </div>

      <div className="card">
        <h3>Existing Markets</h3>
        {markets.map((m) => (
          <div
            key={m.id}
            style={{
              padding: "0.75rem 0",
              borderBottom: "1px solid #1f2630",
              display: "flex",
              alignItems: "center",
              gap: "0.75rem",
            }}
          >
            <div style={{ flex: 1 }}>
              <strong>#{m.id}</strong> {m.question}{" "}
              <span style={{ color: "#9eb3c2" }}>({m.status})</span>
            </div>
            {m.status === "open" && (
              <>
                <button className="button" onClick={() => handleResolve(m.id, "yes")}>
                  Resolve YES
                </button>
                <button className="button secondary" onClick={() => handleResolve(m.id, "no")}>
                  Resolve NO
                </button>
              </>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
