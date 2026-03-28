import { useEffect, useState } from "react";

import { getPortfolioScenarios } from "@/lib/api";
import type { PortfolioScenario } from "@/lib/types";

export function PortfolioScenariosPage() {
  const [scenarios, setScenarios] = useState<PortfolioScenario[]>([]);

  useEffect(() => {
    void getPortfolioScenarios().then(setScenarios);
  }, []);

  return (
    <div className="page">
      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">시나리오</p>
            <h2>포트폴리오 시나리오</h2>
          </div>
        </div>
        <div className="list-grid">
          {scenarios.map((scenario) => (
            <article key={scenario.name} className="list-card">
              <h3>{scenario.name}</h3>
              <p>{scenario.description ?? "설명 없음"}</p>
            </article>
          ))}
          {scenarios.length === 0 ? (
            <article className="list-card">
              <h3>아직 저장된 시나리오가 없습니다.</h3>
              <p>학습용 대시보드 단계에서는 보조 기능으로 유지합니다.</p>
            </article>
          ) : null}
        </div>
      </section>
    </div>
  );
}
