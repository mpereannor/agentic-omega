import { useState, useEffect, useCallback, useRef } from "react";
import type { LiveEvent, ManualRunState, ManualStep } from "../api/types";
import { makeInitialSteps } from "../data/manualRunSteps";

interface UseManualRunOptions {
  scenarioId: string;
  toolEvents: LiveEvent[];
  isRunning: boolean;
}

function cloneSteps(steps: ManualStep[]): ManualStep[] {
  return steps.map((s) => ({ ...s, tools: s.tools.map((t) => ({ ...t })) }));
}

export function useManualRun({ scenarioId, toolEvents, isRunning }: UseManualRunOptions) {
  const [state, setState] = useState<ManualRunState>(() => ({
    scenarioId,
    steps: makeInitialSteps(scenarioId),
    currentStepIndex: 0,
    revealedUpTo: -1,
    runComplete: false,
  }));

  const processedCount = useRef(0);

  // Process newly arrived tool events and advance step state machine
  useEffect(() => {
    const newEvents = toolEvents.slice(processedCount.current);
    if (newEvents.length === 0) return;
    processedCount.current = toolEvents.length;

    setState((prev) => {
      const steps = cloneSteps(prev.steps);

      for (const event of newEvents) {
        if (event.type === "tool_start" && event.tool_name) {
          // Find earliest non-revealed step that has this tool unfired
          for (const step of steps) {
            if (step.status === "revealed") continue;
            const tool = step.tools.find((t) => t.toolName === event.tool_name && !t.firedAt);
            if (tool) {
              tool.firedAt = event.timestamp;
              if (step.status === "pending") step.status = "active";
              break;
            }
          }
        }

        if (event.type === "tool_end" && event.tool_name) {
          for (const step of steps) {
            if (step.status === "revealed") continue;
            const tool = step.tools.find(
              (t) => t.toolName === event.tool_name && t.firedAt && !t.completedAt
            );
            if (tool) {
              tool.completedAt = event.timestamp;
              if (step.status === "active" && step.tools.every((t) => !!t.completedAt)) {
                step.status = "awaiting-continue";
              }
              break;
            }
          }
        }
      }

      const currentStepIndex = steps.findIndex(
        (s) => s.status === "active" || s.status === "awaiting-continue"
      );

      return {
        ...prev,
        steps,
        currentStepIndex: currentStepIndex === -1 ? prev.currentStepIndex : currentStepIndex,
      };
    });
  }, [toolEvents]);

  // When run ends, surface any remaining active/pending steps as awaiting-continue
  useEffect(() => {
    if (isRunning) return;
    setState((prev) => {
      if (prev.runComplete) return prev;
      const steps = cloneSteps(prev.steps);
      for (const step of steps) {
        if (step.status === "active" || step.status === "pending") {
          // Mark any partially-fired tools as completed
          for (const t of step.tools) {
            if (t.firedAt && !t.completedAt) t.completedAt = new Date().toISOString();
          }
          step.status = "awaiting-continue";
        }
      }
      const currentStepIndex = steps.findIndex((s) => s.status === "awaiting-continue");
      return {
        ...prev,
        steps,
        currentStepIndex: currentStepIndex === -1 ? prev.currentStepIndex : currentStepIndex,
        runComplete: true,
      };
    });
  }, [isRunning]);

  const handleContinue = useCallback(() => {
    setState((prev) => {
      const steps = cloneSteps(prev.steps);
      const idx = steps.findIndex((s) => s.status === "awaiting-continue");
      if (idx === -1) return prev;
      steps[idx].status = "revealed";
      const nextActive = steps.findIndex(
        (s) => s.status === "active" || s.status === "awaiting-continue"
      );
      return {
        ...prev,
        steps,
        revealedUpTo: Math.max(prev.revealedUpTo, idx),
        currentStepIndex: nextActive === -1 ? prev.currentStepIndex : nextActive,
      };
    });
  }, []);

  const canContinue = state.steps.some((s) => s.status === "awaiting-continue");
  const allRevealed =
    state.runComplete && state.steps.every((s) => s.status === "revealed");

  return { state, handleContinue, canContinue, allRevealed };
}
