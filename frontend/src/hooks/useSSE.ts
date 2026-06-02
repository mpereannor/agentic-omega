import { useEffect, useRef, useState } from "react";
import { api } from "../api/client";
import type { LiveEvent } from "../api/types";

const MAX_EVENTS = 200;

export function useSSE() {
  const [events, setEvents] = useState<LiveEvent[]>([]);
  const [connected, setConnected] = useState(false);
  const [isPipelineRunning, setIsPipelineRunning] = useState(false);
  const [isManualRunning,   setIsManualRunning]   = useState(false);
  const [activePipelineScenarioId, setActivePipelineScenarioId] = useState<string | null>(null);
  const [activeManualScenarioId,   setActiveManualScenarioId]   = useState<string | null>(null);
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    const es = new EventSource(api.sseUrl("/events"));
    esRef.current = es;

    es.onopen = () => setConnected(true);
    es.onerror = () => setConnected(false);

    es.onmessage = (e: MessageEvent<string>) => {
      try {
        const event = JSON.parse(e.data) as LiveEvent;
        setEvents((prev) => [event, ...prev].slice(0, MAX_EVENTS));

        const isManual = event.run_mode === "manual";

        if (event.type === "run_start") {
          if (isManual) {
            setIsManualRunning(true);
            setActiveManualScenarioId(event.scenario ?? null);
          } else {
            setIsPipelineRunning(true);
            setActivePipelineScenarioId(event.scenario ?? null);
          }
        } else if (
          event.type === "run_complete" ||
          event.type === "run_error" ||
          event.type === "run_stopped"
        ) {
          if (isManual) {
            setIsManualRunning(false);
            setActiveManualScenarioId(null);
          } else {
            setIsPipelineRunning(false);
            setActivePipelineScenarioId(null);
          }
        }
      } catch {
        // ignore malformed frames
      }
    };

    // Restore running state if a scenario is in progress (e.g. after page refresh)
    api.getActiveRun().then((info) => {
      if (!info.active) return;
      if (info.pipeline?.active) {
        setIsPipelineRunning(true);
        setActivePipelineScenarioId(info.pipeline.scenario_id ?? null);
      }
      if (info.manual?.active) {
        setIsManualRunning(true);
        setActiveManualScenarioId(info.manual.scenario_id ?? null);
      }
    }).catch(() => undefined);

    return () => {
      es.close();
      setConnected(false);
    };
  }, []);

  const clearEvents = () => setEvents([]);

  const forceStopRunning = (mode: "pipeline" | "manual") => {
    if (mode === "manual") {
      setIsManualRunning(false);
      setActiveManualScenarioId(null);
    } else {
      setIsPipelineRunning(false);
      setActivePipelineScenarioId(null);
    }
  };

  // All tool events (for backward-compat / activity feed)
  const toolEvents = events.filter((e) => e.type === "tool_start" || e.type === "tool_end");

  // Pipeline-only events (everything that is NOT tagged manual)
  const pipelineEvents = events.filter((e) => e.run_mode !== "manual");

  // Manual-only tool events (for ManualRunPanel step tracking)
  const manualToolEvents = events.filter(
    (e) => e.run_mode === "manual" && (e.type === "tool_start" || e.type === "tool_end"),
  );

  return {
    events,
    toolEvents,
    pipelineEvents,
    manualToolEvents,
    connected,
    clearEvents,
    forceStopRunning,
    isPipelineRunning,
    isManualRunning,
    activePipelineScenarioId,
    activeManualScenarioId,
  };
}
