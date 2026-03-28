import { useEffect, useState } from "react";

import { getSignals } from "@/lib/api";
import type { SignalItem } from "@/lib/types";

export function SignalsPage() {
  const [signals, setSignals] = useState<SignalItem[]>([]);

  useEffect(() => {
    void getSignals().then(setSignals);
  }, []);

  return (
    <div className="page">
      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">시그널</p>
            <h2>시그널 해석</h2>
          </div>
        </div>
        <div className="list-grid">
          {signals.length > 0 ? (
            signals.map((signal) => (
              <article key={`${signal.signal_type}-${signal.horizon}`} className="list-card">
                <h3>{signal.signal_type}</h3>
                <p>{signal.rationale}</p>
              </article>
            ))
          ) : (
            <article className="list-card">
              <h3>아직 계산된 시그널이 없습니다.</h3>
              <p>거시 데이터와 이벤트를 먼저 수집한 뒤 시그널 재계산을 실행해 주세요.</p>
            </article>
          )}
        </div>
      </section>
    </div>
  );
}
