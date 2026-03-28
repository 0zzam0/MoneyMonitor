import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { AssetsPage } from "@/routes/assets-page";

const fetchMock = vi.fn();
let latestEventSource: MockEventSource | null = null;

class MockEventSource {
  listeners = new Map<string, Set<(event: MessageEvent<string>) => void>>();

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

describe("AssetsPage", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    latestEventSource = null;
    fetchMock.mockImplementation((input: RequestInfo | URL) => {
      const url = String(input);
      const data = url.includes("country=KR")
        ? [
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
          ]
        : [
            {
              ticker: "SPY",
              name: "SPDR S&P 500 ETF Trust",
              country: "US",
              theme: "broad_market",
              vehicle: "etf",
              learning_label: "미국 대형주 전체 방향을 보는 가장 기본적인 ETF입니다.",
              sensitivity_tags: ["risk_off"],
              close: 528.55,
              change_percent: 0.85,
              observed_at: "2026-03-20T00:00:00",
            },
          ];

      return Promise.resolve(new Response(JSON.stringify(data)));
    });

    vi.stubGlobal("fetch", fetchMock);
    vi.stubGlobal("EventSource", MockEventSource);
  });

  it("filters dashboard assets by country and theme and patches live KR quotes", async () => {
    const user = userEvent.setup();

    render(<AssetsPage />);

    expect(await screen.findByText("SPY")).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("국가"), "KR");
    await user.selectOptions(screen.getByLabelText("테마"), "us_index");
    await user.click(screen.getByRole("button", { name: "필터 적용" }));

    await waitFor(() => {
      expect(fetchMock).toHaveBeenLastCalledWith("/api/dashboard/assets?country=KR&theme=us_index");
    });
    expect(await screen.findByText("360750")).toBeInTheDocument();
    expect(latestEventSource?.url).toBe("/api/stream/market/kr");

    await act(async () => {
      latestEventSource?.emit("snapshot", {
        quotes: [],
        status: {
          key: "weekend",
          label: "주말 대기",
          message: "주말이라 KR 실시간 체결이 들어오지 않습니다.",
          configured: true,
          connected: true,
          market_phase: "weekend",
          stale: false,
          last_quote_at: "2026-03-22T09:30:01+09:00",
        },
      });
    });

    expect(screen.getByText("주말 대기")).toBeInTheDocument();
    expect(screen.getByText("주말이라 KR 실시간 체결이 들어오지 않습니다.")).toBeInTheDocument();

    await act(async () => {
      latestEventSource?.emit("quote", {
        ticker: "360750",
        close: 15910,
        change_percent: 2.1,
        observed_at: "2026-03-22T09:30:01+09:00",
      });
    });

    expect(await screen.findByText("15,910")).toBeInTheDocument();
    expect(screen.getByText("2.10%")).toBeInTheDocument();

    await act(async () => {
      latestEventSource?.emit("status", {
        key: "after_hours",
        label: "장외 대기",
        message: "국내 장이 닫혀 있어 마지막 스냅샷만 표시합니다.",
        configured: true,
        connected: true,
        market_phase: "after_hours",
        stale: false,
        last_quote_at: "2026-03-28T15:30:00+09:00",
      });
    });

    expect(await screen.findByText("국내 장이 닫혀 있어 마지막 스냅샷만 표시합니다.")).toBeInTheDocument();
  });
});
