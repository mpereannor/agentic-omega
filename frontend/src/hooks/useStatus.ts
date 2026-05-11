import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { StatusSnapshot } from "../api/types";

export function useStatus(intervalMs = 5000) {
  const [status, setStatus] = useState<StatusSnapshot | null>(null);

  useEffect(() => {
    const fetch = () =>
      api.get<StatusSnapshot>("/status").then(setStatus).catch(() => undefined);
    fetch();
    const id = setInterval(fetch, intervalMs);
    return () => clearInterval(id);
  }, [intervalMs]);

  return { status };
}
