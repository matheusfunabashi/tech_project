import { Market, Position, User } from "../types/api";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:5000";

async function jsonFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.error || "Request failed");
  }
  return res.json();
}

export async function bootstrapUser(address: string): Promise<User> {
  const data = await jsonFetch<{ user: User }>("/api/auth/bootstrap", {
    method: "POST",
    body: JSON.stringify({ address }),
  });
  return data.user;
}

export async function fetchMarkets(): Promise<Market[]> {
  const data = await jsonFetch<{ markets: Market[] }>("/api/markets/");
  return data.markets;
}

export async function fetchMarket(id: string): Promise<Market> {
  const data = await jsonFetch<{ market: Market }>(`/api/markets/${id}`);
  return data.market;
}

export async function placeOrder(address: string, marketId: string, side: string, size: number) {
  return jsonFetch<{ cost: number; prices_after: { yes: number; no: number }; balance: number }>(
    `/api/markets/${marketId}/buy`,
    {
      method: "POST",
      body: JSON.stringify({ address, side, size }),
    }
  );
}

export async function fetchPositions(address: string) {
  return jsonFetch<{ positions: Position[]; balance: number }>(`/api/users/${address}/positions`);
}

export async function createMarket(payload: {
  question: string;
  description: string;
  category: string;
  close_time: string;
  liquidity: number;
}) {
  return jsonFetch<{ market: Market }>("/api/markets/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function resolveMarket(marketId: string, outcome: string) {
  return jsonFetch(`/api/markets/${marketId}/resolve`, {
    method: "POST",
    body: JSON.stringify({ outcome }),
  });
}

export async function submitKyc(address: string, faceImage: string, documentImage: string) {
  return jsonFetch<{ status: string }>("/api/kyc/submit", {
    method: "POST",
    body: JSON.stringify({ address, face_image: faceImage, document_image: documentImage }),
  });
}

export async function getKycStatus(address: string) {
  return jsonFetch<{ status: string }>(`/api/kyc/status?address=${address}`);
}

// Company API functions
export async function fetchCompanyMarkets(apiKey: string) {
  return jsonFetch<{ markets: Market[] }>("/api/company/markets", {
    headers: { "X-API-Key": apiKey },
  });
}

export async function createCompanyMarket(apiKey: string, payload: {
  question: string;
  description?: string;
  category?: string;
  close_time?: string;
}) {
  return jsonFetch<{ market: Market }>("/api/company/markets", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-API-Key": apiKey },
    body: JSON.stringify(payload),
  });
}

export async function fetchCompanyMarket(apiKey: string, marketId: string) {
  return jsonFetch<{ market: Market }>(`/api/company/markets/${marketId}`, {
    headers: { "X-API-Key": apiKey },
  });
}

export async function fetchCompanyProbability(apiKey: string, marketId: number) {
  return jsonFetch<{ yes_probability: number; no_probability: number }>(`/api/company/markets/${marketId}/probability`, {
    headers: { "X-API-Key": apiKey },
  });
}

