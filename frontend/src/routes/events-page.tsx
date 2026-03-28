import { useEffect, useState } from "react";

import { getEvents } from "@/lib/api";
import type { EventItem } from "@/lib/types";

export function EventsPage() {
  const [events, setEvents] = useState<EventItem[]>([]);

  useEffect(() => {
    void getEvents().then(setEvents);
  }, []);

  return (
    <div className="page">
      <section className="panel">
        <div className="section-header">
          <div>
            <p className="section-label">이벤트</p>
            <h2>정치·경제 이벤트 피드</h2>
          </div>
        </div>
        <div className="list-grid">
          {events.length > 0 ? (
            events.map((event) => (
              <article key={`${event.source}-${event.occurred_at}-${event.title}`} className="list-card">
                <h3>{event.title}</h3>
                <p>
                  {event.region} · {event.category}
                </p>
              </article>
            ))
          ) : (
            <article className="list-card">
              <h3>아직 수집된 이벤트가 없습니다.</h3>
              <p>이벤트 새로고침을 실행하면 정치·경제 변화가 여기에 쌓입니다.</p>
            </article>
          )}
        </div>
      </section>
    </div>
  );
}
