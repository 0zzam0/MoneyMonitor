import { useEffect, useState } from "react";

import { StatusPanel } from "@/components/status-panel";
import { getDashboardOverview, runJob } from "@/lib/api";
import {
  fallbackRealtimeStatus,
  patchOverviewWithQuote,
  patchOverviewWithQuotes,
  realtimeStatusTone,
  subscribeKrMarketStream,
} from "@/lib/kr-market-stream";
import type { DashboardOverview, DashboardRealtimeStatus } from "@/lib/types";

export function OverviewPage() {
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [realtimeStatus, setRealtimeStatus] = useState<DashboardRealtimeStatus>(
    fallbackRealtimeStatus(),
  );

  async function loadOverview() {
    setLoading(true);
    setError(null);
    try {
      const next = await getDashboardOverview();
      setData(next);
      setRealtimeStatus(next.realtime_status);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "대시보드를 불러오지 못했습니다.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadOverview();
  }, []);

  useEffect(() => {
    const unsubscribe = subscribeKrMarketStream({
      onSnapshot: (snapshot) => {
        setRealtimeStatus(snapshot.status);
        setData((current) => (current ? patchOverviewWithQuotes(current, snapshot.quotes) : current));
      },
      onQuote: (quote) => {
        setData((current) => (current ? patchOverviewWithQuote(current, quote) : current));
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

  async function handleRefresh(jobName: string) {
    await runJob(jobName);
    await loadOverview();
  }

  if (loading) {
    return <section className="panel">대시보드를 불러오는 중입니다.</section>;
  }

  if (error || !data) {
    return <section className="panel">오류: {error ?? "대시보드 데이터가 없습니다."}</section>;
  }

  return (
    <div className="page">
      <section className="overview-top">
        <StatusPanel
          title="KR 실시간"
          label={realtimeStatus.label}
          message={realtimeStatus.message}
          tone={realtimeStatusTone(realtimeStatus)}
        />
        <section className="panel overview-stats">
          <article className="overview-stat">
            <p className="section-label">핵심 변화</p>
            <strong>{data.headline_cards.length}</strong>
            <span>지금 바로 읽어야 할 이벤트 카드 수</span>
          </article>
          <article className="overview-stat">
            <p className="section-label">해석 태그</p>
            <strong>{data.interpretation_tags.length}</strong>
            <span>현재 시장을 설명하는 규칙 기반 태그 수</span>
          </article>
          <article className="overview-stat">
            <p className="section-label">영향 자산</p>
            <strong>{data.affected_assets.length}</strong>
            <span>시그널과 이벤트에 민감한 자산 수</span>
          </article>
        </section>
      </section>

      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">개요</p>
            <h2>오늘의 핵심 변화</h2>
            <p className="section-helper">
              지금 읽어야 할 사건과 해석을 먼저 보고, 숫자는 아래 감시판에서 확인합니다.
            </p>
          </div>
        </div>
        <div className="headline-grid">
          {data.headline_cards.length > 0 ? (
            data.headline_cards.map((card) => (
              <article key={`${card.source}-${card.occurred_at}`} className="headline-card">
                <p className="headline-card__eyebrow">{card.title}</p>
                <h3>{card.headline}</h3>
                <p>{card.why_it_matters}</p>
                <div className="chip-row">
                  {card.tags.map((tag) => (
                    <span key={tag} className="chip chip--soft">
                      {tag}
                    </span>
                  ))}
                </div>
                <p className="headline-card__meta">
                  영향 자산: {card.affected_assets.join(", ")} · 신뢰도 {Math.round(card.confidence * 100)}%
                </p>
              </article>
            ))
          ) : (
            <article className="list-card">
              <h3>아직 핵심 이벤트가 없습니다.</h3>
              <p>이벤트 수집을 실행하면 오늘의 핵심 변화 카드가 여기에 표시됩니다.</p>
            </article>
          )}
        </div>
      </section>

      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">해석</p>
            <h2>시장 해석 태그</h2>
          </div>
        </div>
        {data.interpretation_tags.length > 0 ? (
          <div className="chip-row">
            {data.interpretation_tags.map((tag) => (
              <span key={tag.key} className={`chip chip--${tag.tone}`}>
                {tag.label}
              </span>
            ))}
          </div>
        ) : (
          <p>시그널이 아직 계산되지 않았습니다. 수동 실행에서 시그널 재계산을 눌러주세요.</p>
        )}
      </section>

      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">영향</p>
            <h2>영향 자산</h2>
          </div>
        </div>
        {data.affected_assets.length > 0 ? (
          <div className="asset-grid">
            {data.affected_assets.map((asset) => (
              <article key={asset.ticker} className="asset-card">
                <div className="asset-card__top">
                  <h3>{asset.ticker}</h3>
                  <span className="asset-card__country">{asset.country}</span>
                </div>
                <p className="asset-card__name">{asset.name}</p>
                <p className="asset-card__label">{asset.learning_label}</p>
                <p className="asset-card__price">
                  {asset.close ? asset.close.toLocaleString("ko-KR") : "-"} /{" "}
                  {asset.change_percent ? `${asset.change_percent.toFixed(2)}%` : "-"}
                </p>
              </article>
            ))}
          </div>
        ) : (
          <p>현재 해석 태그와 연결된 자산이 없습니다. 뉴스와 시그널을 먼저 갱신해 주세요.</p>
        )}
      </section>

      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">감시판</p>
            <h2>한미 ETF 감시판</h2>
          </div>
        </div>
        <div className="board-grid">
          {Object.entries(data.market_board).map(([country, assets]) => (
            <div key={country} className="board-column">
              <h3>{country}</h3>
              {assets.length > 0 ? (
                assets.map((asset) => (
                  <div key={`${country}-${asset.ticker}`} className="board-row">
                    <strong>{asset.ticker}</strong>
                    <span>{asset.name}</span>
                  </div>
                ))
              ) : (
                <p>표시할 자산이 없습니다.</p>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">실행</p>
            <h2>수동 실행</h2>
          </div>
        </div>
        <div className="actions-grid">
          {data.refresh_actions.map((action) => (
            <button
              key={action.job_name}
              type="button"
              className="action-button"
              onClick={() => void handleRefresh(action.job_name)}
            >
              {action.label}
            </button>
          ))}
        </div>
      </section>
    </div>
  );
}
