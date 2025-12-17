"use client";

import { useEffect, useState } from "react";
import { useWallet } from "../../context/WalletContext";
import { fetchPositions, getKycStatus, submitKyc } from "../../lib/api";
import { Position } from "../../types/api";

export default function Profile() {
  const { address, connect, user, refreshUser } = useWallet();
  const [positions, setPositions] = useState<Position[]>([]);
  const [kycStatus, setKycStatus] = useState<string>("not_started");
  const [uploading, setUploading] = useState(false);

  const load = async () => {
    if (!address) return;
    const res = await fetchPositions(address);
    setPositions(res.positions);
    const kyc = await getKycStatus(address);
    setKycStatus(kyc.status);
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [address]);

  const toBase64 = (file: File) =>
    new Promise<string>((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result as string);
      reader.onerror = (error) => reject(error);
    });

  const handleKyc = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!address) {
      await connect();
      return;
    }
    const form = e.currentTarget;
    const face = (form.elements.namedItem("face") as HTMLInputElement).files?.[0];
    const doc = (form.elements.namedItem("doc") as HTMLInputElement).files?.[0];
    if (!face || !doc) {
      alert("Please add both images");
      return;
    }
    setUploading(true);
    try {
      const faceStr = await toBase64(face);
      const docStr = await toBase64(doc);
      const res = await submitKyc(address, faceStr, docStr);
      setKycStatus(res.status);
      await refreshUser();
    } finally {
      setUploading(false);
    }
  };

  if (!address) {
    return (
      <div className="card" style={{ marginTop: "1.5rem" }}>
        <p>Please connect MetaMask to view your profile.</p>
        <button className="button" onClick={connect}>
          Connect
        </button>
      </div>
    );
  }

  return (
    <div style={{ marginTop: "1.5rem", display: "grid", gap: "1rem" }}>
      <div className="card">
        <h2>Wallet</h2>
        <p>Address: {address}</p>
        <p>Balance: {user?.balance.toFixed(2)} demo tokens</p>
      </div>

      <div className="card">
        <h3>KYC (simulated AI)</h3>
        <p>Status: {kycStatus}</p>
        <form onSubmit={handleKyc}>
          <label>Face image</label>
          <input type="file" name="face" accept="image/*" />
          <label>Document image</label>
          <input type="file" name="doc" accept="image/*" />
          <button className="button" type="submit" disabled={uploading}>
            {uploading ? "Submitting..." : "Submit for verification"}
          </button>
        </form>
      </div>

      <div className="card">
        <h3>Positions</h3>
        {positions.map((pos) => (
          <div key={pos.market_id} style={{ borderBottom: "1px solid #1f2630", padding: "0.5rem 0" }}>
            <strong>{pos.market.question}</strong>
            <div style={{ color: "#9eb3c2" }}>
              Yes {pos.yes_shares.toFixed(2)} / No {pos.no_shares.toFixed(2)} | PnL: {pos.pnl.toFixed(3)}
            </div>
          </div>
        ))}
        {positions.length === 0 && <p>No positions yet. Trade a market to see them here.</p>}
      </div>
    </div>
  );
}
