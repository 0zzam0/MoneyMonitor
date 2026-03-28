import type {
  DashboardOverview,
  DashboardAsset,
  DashboardRealtimeStatus,
  KrLiveQuote,
  MarketStreamSnapshot,
  MarketStreamStatus,
} from "@/lib/types";

type StreamHandlers = {
  onSnapshot?: (payload: MarketStreamSnapshot) => void;
  onQuote?: (payload: KrLiveQuote) => void;
  onStatus?: (payload: MarketStreamStatus) => void;
  onError?: () => void;
};

export function subscribeKrMarketStream(handlers: StreamHandlers): () => void {
  const source = new EventSource("/api/stream/market/kr");

  source.addEventListener("snapshot", (event) => {
    handlers.onSnapshot?.(JSON.parse(event.data) as MarketStreamSnapshot);
  });
  source.addEventListener("quote", (event) => {
    handlers.onQuote?.(JSON.parse(event.data) as KrLiveQuote);
  });
  source.addEventListener("status", (event) => {
    handlers.onStatus?.(JSON.parse(event.data) as MarketStreamStatus);
  });
  source.onerror = () => {
    handlers.onError?.();
  };

  return () => source.close();
}

export function fallbackRealtimeStatus(): DashboardRealtimeStatus {
  return {
    key: "connecting",
    label: "연결 대기",
    message: "KIS 연결 상태를 확인하는 중입니다.",
    configured: false,
    connected: false,
    market_phase: "after_hours",
    stale: false,
    last_quote_at: null,
  };
}

export function patchAssetsWithQuote(
  assets: DashboardAsset[],
  quote: KrLiveQuote,
): DashboardAsset[] {
  return assets.map((asset) => patchAssetWithQuote(asset, quote));
}

export function patchOverviewWithQuotes(
  overview: DashboardOverview,
  quotes: KrLiveQuote[],
): DashboardOverview {
  return quotes.reduce((current, quote) => patchOverviewWithQuote(current, quote), overview);
}

export function patchOverviewWithQuote(
  overview: DashboardOverview,
  quote: KrLiveQuote,
): DashboardOverview {
  return {
    ...overview,
    affected_assets: patchAssetsWithQuote(overview.affected_assets, quote),
    market_board: Object.fromEntries(
      Object.entries(overview.market_board).map(([country, assets]) => [
        country,
        patchAssetsWithQuote(assets, quote),
      ]),
    ),
  };
}

export function formatRealtimeStatus(status: MarketStreamStatus): string {
  return status.label;
}

export function realtimeStatusTone(status: MarketStreamStatus): "live" | "watch" | "muted" {
  if (status.key == "live") {
    return "live";
  }
  if (status.key == "disabled") {
    return "muted";
  }
  return "watch";
}

function patchAssetWithQuote(asset: DashboardAsset, quote: KrLiveQuote): DashboardAsset {
  if (asset.ticker !== quote.ticker) {
    return asset;
  }
  return {
    ...asset,
    close: quote.close ?? asset.close,
    change_percent: quote.change_percent ?? asset.change_percent,
    observed_at: quote.observed_at ?? asset.observed_at,
  };
}
