import Link from "next/link";
import { Market } from "../types/api";
import ESGBadge from "./ESGBadge";

export default function MarketCard({ market }: { market: Market }) {
  return (
    <div className="card" style={{ marginBottom: "1rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <div style={{ color: "#9eb3c2", fontSize: "0.85rem" }}>{market.category}</div>
          <h3 style={{ margin: "0.4rem 0" }}>{market.question}</h3>
        </div>
        <ESGBadge market={market} />
      </div>
      <p style={{ color: "#9eb3c2" }}>{market.description}</p>
      <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
        <span>Yes: {(market.prices?.yes ?? 0.5).toFixed(2)}</span>
        <span>No: {(market.prices?.no ?? 0.5).toFixed(2)}</span>
        <span
          style={{
            padding: "0.3rem 0.7rem",
            borderRadius: 10,
            background: market.status === "open" ? "#142919" : "#2b1a1a",
            color: market.status === "open" ? "#6de38c" : "#e36d6d",
            fontSize: "0.85rem",
          }}
        >
          {market.status}
        </span>
        <Link href={`/markets/${market.id}`} className="button" style={{ marginLeft: "auto" }}>
          View
        </Link>
      </div>
    </div>
  );
}
