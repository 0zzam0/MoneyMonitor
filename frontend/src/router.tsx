import { createBrowserRouter } from "react-router-dom";

import { AppShell } from "@/components/app-shell";
import { AssetsPage } from "@/routes/assets-page";
import { EventsPage } from "@/routes/events-page";
import { OverviewPage } from "@/routes/overview-page";
import { PortfolioScenariosPage } from "@/routes/portfolio-scenarios-page";
import { SignalsPage } from "@/routes/signals-page";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppShell />,
    children: [
      { index: true, element: <OverviewPage /> },
      { path: "assets", element: <AssetsPage /> },
      { path: "events", element: <EventsPage /> },
      { path: "signals", element: <SignalsPage /> },
      { path: "portfolio-scenarios", element: <PortfolioScenariosPage /> },
    ],
  },
]);
