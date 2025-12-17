"use client";

import { useState } from "react";
import { createCompanyMarket, fetchCompanyMarkets, fetchCompanyMarket, fetchCompanyProbability } from "../../lib/api";

export default function CompanyDashboard() {
  const [apiKey, setApiKey] = useState("techcorp-key-123"); // Hardcoded for demo
  const [markets, setMarkets] = useState<any[]>([]);
  const [form, setForm] = useState({
    question: "",
    description: "",
    category: "",
    close_time: "",
  });
  const [status, setStatus] = useState<string | null>(null);

  const loadMarkets = async () => {
    try {
      const data = await fetchCompanyMarkets(apiKey);
      setMarkets(data.markets);
      setStatus("Markets loaded");
    } catch (err: any) {
      setStatus(err.message);
    }
  };

  const createMarket = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await createCompanyMarket(apiKey, form);
      setStatus("Market created");
      setForm({ question: "", description: "", category: "", close_time: "" });
      loadMarkets();
    } catch (err: any) {
      setStatus(err.message);
    }
  };

  const viewProbability = async (marketId: number) => {
    try {
      const data = await fetchCompanyProbability(apiKey, marketId);
      alert(`Yes: ${(data.yes_probability * 100).toFixed(2)}%, No: ${(data.no_probability * 100).toFixed(2)}%`);
    } catch (err: any) {
      alert(err.message);
    }
  };

  return (
    <div className="card" style={{ marginTop: "1.5rem" }}>
      <h2>Company Dashboard</h2>
      <p>Demo B2B Prediction-as-a-Service API.</p>
      {status && <p>{status}</p>}

      <div style={{ marginBottom: "1rem" }}>
        <label>API Key</label>
        <input value={apiKey} onChange={(e) => setApiKey(e.target.value)} />
        <button className="button" onClick={loadMarkets}>Load My Markets</button>
      </div>

      <form onSubmit={createMarket} style={{ display: "grid", gap: "0.5rem", marginBottom: "1rem" }}>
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
        />
        <input
          placeholder="Category"
          value={form.category}
          onChange={(e) => setForm({ ...form, category: e.target.value })}
        />
        <input
          type="datetime-local"
          value={form.close_time}
          onChange={(e) => setForm({ ...form, close_time: e.target.value })}
        />
        <button className="button" type="submit">Create Market</button>
      </form>

      <h3>My Markets</h3>
      {markets.map((m) => (
        <div key={m.id} style={{ border: "1px solid #1f2630", padding: "0.5rem", marginBottom: "0.5rem" }}>
          <p><strong>{m.question}</strong></p>
          <p>{m.description}</p>
          <p>Status: {m.status}</p>
          <button className="button" onClick={() => viewProbability(m.id)}>View Probability</button>
        </div>
      ))}
    </div>
  );
}