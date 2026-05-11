import { useEffect, useRef, useState } from "react";
import { api } from "../api/client";
import type { LiveEvent } from "../api/types";

const MAX_EVENTS = 200;

export function useSSE() {
  const [events, setEvents] = useState<LiveEvent[]>([]);
  const [connected, setConnected] = useState(false);
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    const es = new EventSource(api.sseUrl("/events/stream"));
    esRef.current = es;

    es.onopen = () => setConnected(true);
    es.onerror = () => setConnected(false);

    es.onmessage = (e: MessageEvent<string>) => {
      try {
        const event = JSON.parse(e.data) as LiveEvent;
        setEvents((prev) => [event, ...prev].slice(0, MAX_EVENTS));
      } catch {
        // ignore malformed frames
      }
    };

    return () => {
      es.close();
      setConnected(false);
    };
  }, []);

  const clearEvents = () => setEvents([]);

  return { events, connected, clearEvents };
}
