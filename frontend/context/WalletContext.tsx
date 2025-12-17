"use client";

import { createContext, ReactNode, useContext, useEffect, useState } from "react";
import { ethers } from "ethers";
import { bootstrapUser } from "../lib/api";
import { User } from "../types/api";

type WalletContextType = {
  address: string | null;
  user: User | null;
  connect: () => Promise<void>;
  refreshUser: () => Promise<void>;
};

const WalletContext = createContext<WalletContextType>({
  address: null,
  user: null,
  connect: async () => {},
  refreshUser: async () => {},
});

export function WalletProvider({ children }: { children: ReactNode }) {
  const [address, setAddress] = useState<string | null>(null);
  const [user, setUser] = useState<User | null>(null);

  const connect = async () => {
    if (!(window as any).ethereum) {
      alert("MetaMask required for this demo (no real transactions happen).");
      return;
    }
    const provider = new ethers.BrowserProvider((window as any).ethereum);
    const accounts = await provider.send("eth_requestAccounts", []);
    const addr = (accounts[0] as string).toLowerCase();
    setAddress(addr);
    const resp = await bootstrapUser(addr);
    setUser(resp);
    localStorage.setItem("demo-address", addr);
  };

  const refreshUser = async () => {
    if (!address) return;
    const resp = await bootstrapUser(address);
    setUser(resp);
  };

  useEffect(() => {
    const stored = localStorage.getItem("demo-address");
    if (stored) {
      setAddress(stored);
      bootstrapUser(stored).then(setUser).catch(() => {});
    }
  }, []);

  return (
    <WalletContext.Provider value={{ address, user, connect, refreshUser }}>
      {children}
    </WalletContext.Provider>
  );
}

export const useWallet = () => useContext(WalletContext);
