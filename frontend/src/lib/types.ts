export type InterpretationTag = {
  key: string;
  label: string;
  tone: string;
  count: number;
};

export type DashboardAsset = {
  ticker: string;
  name: string;
  country: string;
  theme: string;
  vehicle: string;
  learning_label?: string | null;
  sensitivity_tags: string[];
  close?: number | null;
  change_percent?: number | null;
  observed_at?: string | null;
};

export type HeadlineCard = {
  title: string;
  headline: string;
  why_it_matters: string;
  affected_assets: string[];
  confidence: number;
  tags: string[];
  occurred_at: string;
  source: string;
};

export type RefreshAction = {
  job_name: string;
  label: string;
};

export type DashboardOverview = {
  headline_cards: HeadlineCard[];
  interpretation_tags: InterpretationTag[];
  affected_assets: DashboardAsset[];
  market_board: Record<string, DashboardAsset[]>;
  realtime_status: DashboardRealtimeStatus;
  refresh_actions: RefreshAction[];
};

export type DashboardRealtimeStatus = {
  key: string;
  label: string;
  message: string;
  configured: boolean;
  connected: boolean;
  market_phase: string;
  stale: boolean;
  last_quote_at?: string | null;
};

export type KrLiveQuote = {
  ticker: string;
  close?: number | null;
  change_percent?: number | null;
  observed_at?: string | null;
};

export type MarketStreamStatus = DashboardRealtimeStatus;

export type MarketStreamSnapshot = {
  quotes: KrLiveQuote[];
  status: DashboardRealtimeStatus;
};

export type EventItem = {
  title: string;
  category: string;
  region: string;
  occurred_at: string;
  severity: number;
  source: string;
  original_url?: string | null;
  tags?: string[] | null;
};

export type SignalItem = {
  signal_type: string;
  direction: string;
  strength: number;
  confidence: number;
  horizon: string;
  rationale: string;
};

export type PortfolioScenario = {
  name: string;
  description?: string | null;
  items: Array<{ ticker: string; weight: number }>;
  total_weight: number;
};
