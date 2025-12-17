import { Market } from "../types/api";

export default function ESGBadge({ market }: { market: Market }) {
  return (
    <div
      style={{
        display: "inline-flex",
        gap: "0.35rem",
        padding: "0.35rem 0.6rem",
        borderRadius: 12,
        background: "#11202d",
        color: "#8dd1ff",
        fontSize: "0.85rem",
      }}
    >
      <strong>ESG</strong>
      <span>{market.overall_esg_score}</span>
    </div>
  );
}
