import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { AuditResponse } from "../api/types";

export function useAudit(platform = "both", intervalMs = 5000) {
  const [audit, setAudit] = useState<AuditResponse | null>(null);

  useEffect(() => {
    const fetch = () =>
      api.get<AuditResponse>(`/audit?platform=${platform}`).then(setAudit).catch(() => undefined);
    fetch();
    const id = setInterval(fetch, intervalMs);
    return () => clearInterval(id);
  }, [platform, intervalMs]);

  return { audit };
}
