import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { AgentsResponse } from "../api/types";

export function useAgents() {
  const [agents, setAgents] = useState<AgentsResponse | null>(null);

  useEffect(() => {
    api.get<AgentsResponse>("/agents").then(setAgents).catch(() => undefined);
  }, []);

  return { agents };
}
