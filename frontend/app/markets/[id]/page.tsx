"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { useWallet } from "../../../context/WalletContext";
import { fetchMarket, fetchPositions, placeOrder } from "../../../lib/api";
import { Market, Position } from "../../../types/api";
import ESGBadge from "../../../components/ESGBadge";

export default function MarketDetail() {
  const params = useParams();
  const marketId = params?.id as string;
  const { address, connect, refreshUser, user } = useWallet();
  const [market, setMarket] = useState<Market | null>(null);
  const [positions, setPositions] = useState<Position[]>([]);
  const [side, setSide] = useState<"yes" | "no">("yes");
  const [size, setSize] = useState(10);
  const [status, setStatus] = useState<string | null>(null);

  const load = async () => {
    const m = await fetchMarket(marketId);
    setMarket(m);
    if (address) {
      const p = await fetchPositions(address);
      setPositions(p.positions.filter((pos) => `${pos.market_id}` === marketId));
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [marketId, address]);

  const submitOrder = async () => {
    if (!address) {
      await connect();
      return;
    }
    try {
      const res = await placeOrder(address, marketId, side, size);
      setStatus(`Filled for ${res.cost.toFixed(2)} tokens`);
      await load();
      await refreshUser();
    } catch (err: any) {
      setStatus(err.message);
    }
  };

  const position = positions[0];

  if (!market) return <p>Loading...</p>;

  return (
    <div className="card" style={{ marginTop: "1.5rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <p style={{ color: "#9eb3c2" }}>{market.category}</p>
          <h2>{market.question}</h2>
        </div>
        <ESGBadge market={market} />
      </div>
      <p style={{ color: "#9eb3c2" }}>{market.description}</p>
      <div style={{ display: "flex", gap: "1rem", margin: "1rem 0" }}>
        <div className="card" style={{ flex: 1 }}>
          <h4>Current Prices</h4>
          <p>Yes: {market.prices.yes.toFixed(3)}</p>
          <p>No: {market.prices.no.toFixed(3)}</p>
        </div>
        <div className="card" style={{ flex: 1 }}>
          <h4>Place Order</h4>
          <label>Side</label>
          <select value={side} onChange={(e) => setSide(e.target.value as "yes" | "no")}>
            <option value="yes">Yes</option>
            <option value="no">No</option>
          </select>
          <label>Size (shares)</label>
          <input type="number" value={size} onChange={(e) => setSize(Number(e.target.value))} />
          <button className="button" onClick={submitOrder}>
            {address ? "Submit" : "Connect to trade"}
          </button>
          {status && <p style={{ color: "#9eb3c2" }}>{status}</p>}
          {user && <p style={{ color: "#9eb3c2" }}>Balance: {user.balance.toFixed(2)}</p>}
        </div>
      </div>
      {position && (
        <div className="card">
          <h4>Your Position</h4>
          <p>
            Yes: {position.yes_shares.toFixed(2)} @ {position.avg_price_yes.toFixed(3)} | No:{" "}
            {position.no_shares.toFixed(2)} @ {position.avg_price_no.toFixed(3)}
          </p>
          <p>Unrealized PnL: {position.pnl.toFixed(3)}</p>
        </div>
      )}
    </div>
  );
}
