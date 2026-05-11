import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import type { MetricsUsageResponse, MetricsIncidentsResponse } from "../api/types";

export function useMetricsUsage(days = 90) {
  const [data, setData] = useState<MetricsUsageResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    setLoading(true);
    api
      .get<MetricsUsageResponse>(`/metrics/usage?platform=both&days=${days}`)
      .then((d) => { setData(d); setLoading(false); setError(null); })
      .catch((e: Error) => { setError(e.message); setLoading(false); });
  }, [days]);

  useEffect(() => { refresh(); }, [refresh]);

  return { data, loading, error, refresh };
}

export function useMetricsIncidents(days = 90) {
  const [data, setData] = useState<MetricsIncidentsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    setLoading(true);
    api
      .get<MetricsIncidentsResponse>(`/metrics/incidents?days=${days}`)
      .then((d) => { setData(d); setLoading(false); setError(null); })
      .catch((e: Error) => { setError(e.message); setLoading(false); });
  }, [days]);

  useEffect(() => { refresh(); }, [refresh]);

  return { data, loading, error, refresh };
}