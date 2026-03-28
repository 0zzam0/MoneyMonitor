import { FormEvent, useEffect, useState } from "react";

import { StatusPanel } from "@/components/status-panel";
import { getDashboardAssets } from "@/lib/api";
import {
  fallbackRealtimeStatus,
  patchAssetsWithQuote,
  realtimeStatusTone,
  subscribeKrMarketStream,
} from "@/lib/kr-market-stream";
import type { DashboardAsset, DashboardRealtimeStatus } from "@/lib/types";

export function AssetsPage() {
  const [country, setCountry] = useState("");
  const [theme, setTheme] = useState("");
  const [assets, setAssets] = useState<DashboardAsset[]>([]);
  const [loading, setLoading] = useState(true);
  const [realtimeStatus, setRealtimeStatus] = useState<DashboardRealtimeStatus>(
    fallbackRealtimeStatus(),
  );

  async function loadAssets(filters: { country?: string; theme?: string } = {}) {
    setLoading(true);
    try {
      const next = await getDashboardAssets(filters);
      setAssets(next);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadAssets();
  }, []);

  useEffect(() => {
    const unsubscribe = subscribeKrMarketStream({
      onSnapshot: (snapshot) => {
        setRealtimeStatus(snapshot.status);
        setAssets((current) => snapshot.quotes.reduce(patchAssetsWithQuote, current));
      },
      onQuote: (quote) => {
        setAssets((current) => patchAssetsWithQuote(current, quote));
      },
      onStatus: (status) => {
        setRealtimeStatus(status);
      },
      onError: () => {
        setRealtimeStatus({
          ...fallbackRealtimeStatus(),
          key: "connecting",
          label: "재연결 중",
          message: "실시간 스트림을 다시 연결하는 중입니다.",
        });
      },
    });

    return unsubscribe;
  }, []);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void loadAssets({
      country: country || undefined,
      theme: theme || undefined,
    });
  }

  return (
    <div className="page">
      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">자산</p>
            <h2>KR / US 자산 추적</h2>
            <p className="section-helper">
              국가와 테마를 좁힌 뒤, 지금 영향을 받는 자산을 빠르게 스캔합니다.
            </p>
          </div>
        </div>

        <section className="assets-topbar">
          <StatusPanel
            title="KR 실시간"
            label={realtimeStatus.label}
            message={realtimeStatus.message}
            tone={realtimeStatusTone(realtimeStatus)}
          />
          <article className="panel panel--subtle filter-summary">
            <p className="section-label">필터 상태</p>
            <h3>
              {country || "전체 국가"} / {theme || "전체 테마"}
            </h3>
            <p>현재 필터 기준으로 KR·US 감시 자산을 정리합니다.</p>
          </article>
        </section>

        <form className="filters" onSubmit={handleSubmit}>
          <label>
            국가
            <select value={country} onChange={(event) => setCountry(event.target.value)}>
              <option value="">전체</option>
              <option value="KR">KR</option>
              <option value="US">US</option>
            </select>
          </label>
          <label>
            테마
            <select value={theme} onChange={(event) => setTheme(event.target.value)}>
              <option value="">전체</option>
              <option value="us_index">us_index</option>
              <option value="broad_market">broad_market</option>
              <option value="tech">tech</option>
              <option value="gold">gold</option>
            </select>
          </label>
          <button type="submit" className="action-button">
            필터 적용
          </button>
        </form>

        {loading ? (
          <p>자산 목록을 불러오는 중입니다.</p>
        ) : assets.length > 0 ? (
          <div className="table">
            {assets.map((asset) => (
              <article key={asset.ticker} className="table__row">
                <div className="table__identity">
                  <strong>{asset.ticker}</strong>
                  <p>{asset.name}</p>
                  <div className="chip-row">
                    <span className="chip chip--soft">{asset.country}</span>
                    <span className="chip chip--soft">{asset.theme}</span>
                    {asset.sensitivity_tags.slice(0, 2).map((tag) => (
                      <span key={tag} className="chip chip--soft">
                        {tag}
                      </span>
                    ))}
                  </div>
                </div>
                <div>
                  <p>{asset.vehicle}</p>
                  <p>{asset.learning_label || "학습 메모가 아직 없습니다."}</p>
                </div>
                <div>
                  <p>{asset.close ? asset.close.toLocaleString("ko-KR") : "-"}</p>
                  <p>{asset.change_percent ? `${asset.change_percent.toFixed(2)}%` : "-"}</p>
                </div>
              </article>
            ))}
          </div>
        ) : (
          <article className="list-card">
            <h3>조건에 맞는 자산이 없습니다.</h3>
            <p>국가나 테마 필터를 넓혀서 다시 확인해 보세요.</p>
          </article>
        )}
      </section>
    </div>
  );
}
