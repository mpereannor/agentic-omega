import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import type { MetricsUsersResponse, MetricsProjectsResponse } from "../api/types";

export function useMetricsUsers() {
  const [data, setData] = useState<MetricsUsersResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    setLoading(true);
    api
      .get<MetricsUsersResponse>("/metrics/users")
      .then((d) => { setData(d); setLoading(false); setError(null); })
      .catch((e: Error) => { setError(e.message); setLoading(false); });
  }, []);

  useEffect(() => { refresh(); }, [refresh]);
  return { data, loading, error, refresh };
}

export function useMetricsProjects() {
  const [data, setData] = useState<MetricsProjectsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    setLoading(true);
    api
      .get<MetricsProjectsResponse>("/metrics/projects")
      .then((d) => { setData(d); setLoading(false); setError(null); })
      .catch((e: Error) => { setError(e.message); setLoading(false); });
  }, []);

  useEffect(() => { refresh(); }, [refresh]);
  return { data, loading, error, refresh };
}
