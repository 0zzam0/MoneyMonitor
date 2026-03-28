import type {
  DashboardAsset,
  DashboardOverview,
  EventItem,
  PortfolioScenario,
  SignalItem,
} from "@/lib/types";

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = init ? await fetch(path, init) : await fetch(path);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getDashboardOverview(): Promise<DashboardOverview> {
  return fetchJson<DashboardOverview>("/api/dashboard/overview");
}

export function getDashboardAssets(filters: {
  country?: string;
  theme?: string;
  vehicle?: string;
  tag?: string;
} = {}): Promise<DashboardAsset[]> {
  const params = new URLSearchParams();
  if (filters.country) {
    params.set("country", filters.country);
  }
  if (filters.theme) {
    params.set("theme", filters.theme);
  }
  if (filters.vehicle) {
    params.set("vehicle", filters.vehicle);
  }
  if (filters.tag) {
    params.set("tag", filters.tag);
  }

  const query = params.toString();
  return fetchJson<DashboardAsset[]>(
    query ? `/api/dashboard/assets?${query}` : "/api/dashboard/assets",
  );
}

export function getEvents(): Promise<EventItem[]> {
  return fetchJson<EventItem[]>("/api/events");
}

export function getSignals(): Promise<SignalItem[]> {
  return fetchJson<SignalItem[]>("/api/signals");
}

export function getPortfolioScenarios(): Promise<PortfolioScenario[]> {
  return fetchJson<PortfolioScenario[]>("/api/portfolio-scenarios");
}

export function runJob(jobName: string): Promise<{ status: string; records: number }> {
  return fetchJson<{ status: string; records: number }>(`/api/internal/jobs/run/${jobName}`, {
    method: "POST",
  });
}
