type StatusPanelProps = {
  title: string;
  label: string;
  message: string;
  tone?: "live" | "watch" | "muted";
};

export function StatusPanel({ title, label, message, tone = "watch" }: StatusPanelProps) {
  return (
    <section className={`panel panel--status panel--status-${tone}`}>
      <p className="section-label">{title}</p>
      <div className="status-panel__row">
        <h2>{label}</h2>
      </div>
      <p className="status-panel__message">{message}</p>
    </section>
  );
}
