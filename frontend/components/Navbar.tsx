"use client";

import Link from "next/link";
import { useWallet } from "../context/WalletContext";

export default function Navbar() {
  const { address, connect, user } = useWallet();

  return (
    <nav
      style={{
        borderBottom: "1px solid #1f2630",
        background: "#0b0e13",
        padding: "1rem 1.5rem",
      }}
    >
      <div className="container" style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
        <Link href="/" style={{ fontWeight: 700, color: "#4db6ff" }}>
          Iberia Predict
        </Link>
        <Link href="/dashboard">Markets</Link>
        <Link href="/company">Company</Link>
        <Link href="/profile">Profile</Link>
        <Link href="/admin">Admin</Link>
        <div style={{ marginLeft: "auto", display: "flex", alignItems: "center", gap: "0.75rem" }}>
          {user && (
            <span style={{ color: "#9eb3c2", fontSize: "0.9rem" }}>
              Balance: {user.balance.toFixed(2)} demo tokens
            </span>
          )}
          {address ? (
            <span style={{ padding: "0.45rem 0.9rem", background: "#161b22", borderRadius: 12 }}>
              {address.slice(0, 6)}...{address.slice(-4)}
            </span>
          ) : (
            <button className="button" onClick={connect}>
              Connect MetaMask
            </button>
          )}
        </div>
      </div>
    </nav>
  );
}
