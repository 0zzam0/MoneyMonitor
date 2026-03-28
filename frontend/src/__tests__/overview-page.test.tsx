import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { OverviewPage } from "@/routes/overview-page";

const fetchMock = vi.fn();
let latestEventSource: MockEventSource | null = null;

class MockEventSource {
  listeners = new Map<string, Set<(event: MessageEvent<string>) => void>>();
  onerror: ((event: Event) => void) | null = null;

  constructor(public url: string) {
    latestEventSource = this;
  }

  addEventListener(type: string, listener: (event: MessageEvent<string>) => void) {
    const bucket = this.listeners.get(type) ?? new Set();
    bucket.add(listener);
    this.listeners.set(type, bucket);
  }

  removeEventListener(type: string, listener: (event: MessageEvent<string>) => void) {
    this.listeners.get(type)?.delete(listener);
  }

  emit(type: string, payload: unknown) {
    const event = { data: JSON.stringify(payload) } as MessageEvent<string>;
    this.listeners.get(type)?.forEach((listener) => listener(event));
  }

  close() {
    this.listeners.clear();
  }
}

describe("OverviewPage", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    latestEventSource = null;
    fetchMock.mockImplementation((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);

      if (url.includes("/api/dashboard/overview")) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              headline_cards: [
                {
                  title: "오늘의 핵심 변화",
                  headline: "중동 리스크가 유가를 자극하고 있습니다",
                  why_it_matters: "유가와 안전자산이 민감하게 움직일 수 있습니다.",
                  affected_assets: ["GOLD", "360750"],
                  confidence: 0.9,
                  tags: ["risk_off", "oil_shock"],
                  occurred_at: "2026-03-20T08:30:00Z",
                  source: "newsapi",
                },
              ],
              interpretation_tags: [
                { key: "risk_off", label: "위험회피", tone: "caution", count: 2 },
              ],
              affected_assets: [
                {
                  ticker: "360750",
                  name: "TIGER 미국S&P500",
                  country: "KR",
                  theme: "us_index",
                  vehicle: "etf",
                  learning_label: "원화 계좌로 미국 대형주를 추적하는 대표 ETF입니다.",
                  sensitivity_tags: ["usd_bullish"],
                  close: 15780,
                  change_percent: 1.28,
                  observed_at: "2026-03-20T00:00:00",
                },
              ],
              market_board: {
                KR: [
                  {
                    ticker: "360750",
                    name: "TIGER 미국S&P500",
                    country: "KR",
                    theme: "us_index",
                    vehicle: "etf",
                    learning_label: "",
                    sensitivity_tags: ["usd_bullish"],
                    close: 15780,
                    change_percent: 1.28,
                    observed_at: "2026-03-20T00:00:00",
                  },
                ],
                US: [],
              },
              realtime_status: {
                key: "weekend",
                label: "주말 대기",
                message: "주말이라 KR 실시간 체결이 들어오지 않습니다.",
                configured: true,
                connected: true,
                market_phase: "weekend",
                stale: false,
                last_quote_at: "2026-03-22T09:30:01+09:00",
              },
              refresh_actions: [
                { job_name: "fetch_market_kr", label: "국내 시세 새로고침" },
              ],
            }),
          ),
        );
      }

      if (url.includes("/api/internal/jobs/run/fetch_market_kr") && init?.method === "POST") {
        return Promise.resolve(new Response(JSON.stringify({ status: "accepted", records: 1 })));
      }

      return Promise.reject(new Error(`Unhandled fetch: ${url}`));
    });

    vi.stubGlobal("fetch", fetchMock);
    vi.stubGlobal("EventSource", MockEventSource);
  });

  it("renders guided overview sections, patches realtime prices, and triggers refresh jobs", async () => {
    const user = userEvent.setup();

    render(<OverviewPage />);

    expect(await screen.findByRole("heading", { name: "오늘의 핵심 변화" })).toBeInTheDocument();
    expect(screen.getByText("위험회피")).toBeInTheDocument();
    expect(screen.getAllByText("360750").length).toBeGreaterThan(0);
    expect(latestEventSource?.url).toBe("/api/stream/market/kr");
    expect(screen.getByText("주말 대기")).toBeInTheDocument();
    expect(screen.getByText("주말이라 KR 실시간 체결이 들어오지 않습니다.")).toBeInTheDocument();

    await act(async () => {
      latestEventSource?.emit("quote", {
        ticker: "360750",
        close: 15890,
        change_percent: 2.1,
        observed_at: "2026-03-22T09:30:01+09:00",
      });
    });

    expect(await screen.findByText("15,890 / 2.10%")).toBeInTheDocument();

    await act(async () => {
      latestEventSource?.emit("status", {
        key: "live",
        label: "연결중",
        message: "KR 실시간 연결이 살아 있습니다.",
        configured: true,
        connected: true,
        market_phase: "market_hours",
        stale: false,
        last_quote_at: "2026-03-28T09:20:00+09:00",
      });
    });

    expect(await screen.findByText("KR 실시간 연결이 살아 있습니다.")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "국내 시세 새로고침" }));

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        "/api/internal/jobs/run/fetch_market_kr",
        expect.objectContaining({ method: "POST" }),
      );
    });
  });
});
