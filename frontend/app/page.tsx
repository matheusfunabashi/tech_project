"use client";

import Link from "next/link";
import { useWallet } from "../context/WalletContext";

export default function Home() {
  const { connect, address } = useWallet();
  return (
    <section className="card" style={{ marginTop: "1.5rem" }}>
      <h1>Forseye</h1>
      <p style={{ color: "#9eb3c2", maxWidth: 720 }}>
        Teaching prototype for a Spain/EU sandbox-style, Polymarket-inspired prediction market by Forseye.
        All balances, pricing, and KYC are simulated for classroom use—no real euros or crypto move.
      </p>
      <div style={{ display: "flex", gap: "1rem", marginTop: "1rem" }}>
        <button className="button" onClick={connect}>
          {address ? "Wallet Connected" : "Connect MetaMask"}
        </button>
        <Link href="/dashboard" className="button secondary">
          Browse Markets
        </Link>
      </div>
      <p style={{ marginTop: "1rem", color: "#9eb3c2" }}>
        Designed for CNMV/EU sandbox discussions. Do not use for real compliance or production.
      </p>
    </section>
  );
}

