import { NavLink, Outlet } from "react-router-dom";

const navigation = [
  { to: "/", label: "개요" },
  { to: "/assets", label: "자산" },
  { to: "/events", label: "이벤트" },
  { to: "/signals", label: "시그널" },
  { to: "/portfolio-scenarios", label: "시나리오" },
];

export function AppShell() {
  return (
    <div className="app-shell">
      <header className="hero">
        <div className="hero__backdrop" />
        <div className="hero__content">
          <p className="eyebrow">가이드형 매크로 모니터</p>
          <h1>정치·경제 변화와 한미 ETF 흐름을 한 화면에서 추적합니다.</h1>
          <p className="hero__description">
            숫자만 나열하지 않고, 지금 무슨 일이 벌어지고 있는지와 어떤 자산이 영향을 받는지
            설명형으로 보여주는 운영 대시보드입니다.
          </p>
          <div className="hero__rail">
            <span className="hero__pill">KR / US ETF</span>
            <span className="hero__pill">정치·거시 이벤트</span>
            <span className="hero__pill">실시간 + 규칙 기반 해석</span>
          </div>
        </div>
      </header>
      <div className="layout">
        <aside className="sidebar">
          <nav className="nav">
            {navigation.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) => (isActive ? "nav__link nav__link--active" : "nav__link")}
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </aside>
        <main className="content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
