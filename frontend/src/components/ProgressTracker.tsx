import type { ProgressEvent } from "../types";

const STAGE_ORDER: ProgressEvent["stage"][] = ["fetching", "enriching", "analyzing", "saving", "complete"];

const STAGE_LABELS: Record<ProgressEvent["stage"], string> = {
  fetching: "Fetching resources",
  enriching: "Inspecting resources",
  analyzing: "Analyzing costs with Claude",
  saving: "Saving results",
  complete: "Complete",
  failed: "Failed",
};

export function ProgressTracker({ events }: { events: ProgressEvent[] }) {
  const latest = events[events.length - 1];
  const currentIndex = latest ? STAGE_ORDER.indexOf(latest.stage) : -1;
  const hasFailed = latest?.stage === "failed";

  return (
    <div className="space-y-4">
      <ol className="flex flex-wrap gap-3">
        {STAGE_ORDER.map((stage, index) => {
          const isDone = !hasFailed && index < currentIndex;
          const isActive = !hasFailed && index === currentIndex;
          return (
            <li
              key={stage}
              className={`rounded-full border px-3 py-1 text-sm ${
                isActive
                  ? "border-indigo-500 bg-indigo-50 text-indigo-700"
                  : isDone
                    ? "border-emerald-500 bg-emerald-50 text-emerald-700"
                    : "border-slate-200 bg-slate-50 text-slate-400"
              }`}
            >
              {STAGE_LABELS[stage]}
            </li>
          );
        })}
      </ol>

      {hasFailed && (
        <p className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
          {latest.message ?? "The scan failed."}
        </p>
      )}

      <ul className="space-y-1 text-sm text-slate-500">
        {events.map((event, index) => (
          <li key={index}>{event.message ?? STAGE_LABELS[event.stage]}</li>
        ))}
      </ul>
    </div>
  );
}
