export type Side = "yes" | "no";

export type Market = {
  id: number;
  question: string;
  description: string;
  category: string;
  close_time: string;
  status: string;
  outcome?: string;
  prices: { yes: number; no: number };
  env_score: number;
  social_score: number;
  governance_score: number;
  overall_esg_score: number;
};

export type User = {
  address: string;
  balance: number;
  kyc_status: string;
};

export type Position = {
  market_id: number;
  yes_shares: number;
  no_shares: number;
  avg_price_yes: number;
  avg_price_no: number;
  settled: number;
  pnl: number;
  market: Market;
  prices: { yes: number; no: number };
};
