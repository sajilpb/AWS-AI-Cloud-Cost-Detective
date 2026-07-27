import type { Finding } from "../types";

const SEVERITY_STYLES: Record<Finding["severity"], string> = {
  high: "border-red-200 bg-red-50 text-red-700",
  medium: "border-amber-200 bg-amber-50 text-amber-700",
  low: "border-slate-200 bg-slate-50 text-slate-600",
};

const ISSUE_TYPE_LABELS: Record<Finding["issue_type"], string> = {
  over_provisioned: "Over-provisioned",
  unused: "Unused",
  misconfigured: "Misconfigured",
  storage_logging: "Storage & logging",
};

export function FindingCard({ finding }: { finding: Finding }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <p className="font-medium text-slate-900">{finding.resource_name || finding.resource_id}</p>
          <p className="text-xs text-slate-500">
            {finding.resource_type} · {finding.resource_id}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className={`rounded-full border px-2 py-0.5 text-xs font-medium ${SEVERITY_STYLES[finding.severity]}`}>
            {finding.severity}
          </span>
          <span className="rounded-full border border-indigo-200 bg-indigo-50 px-2 py-0.5 text-xs font-medium text-indigo-700">
            {ISSUE_TYPE_LABELS[finding.issue_type]}
          </span>
        </div>
      </div>

      <p className="mt-3 text-sm text-slate-700">{finding.description}</p>

      {finding.estimated_monthly_savings_usd !== null && (
        <p className="mt-2 text-sm font-medium text-emerald-700">
          Estimated savings: ${finding.estimated_monthly_savings_usd.toFixed(2)}/mo
        </p>
      )}

      <div className="mt-3 rounded-md bg-slate-50 p-3">
        <p className="text-sm text-slate-700">{finding.suggested_fix}</p>
        {finding.fix_command && (
          <pre className="mt-2 overflow-x-auto rounded bg-slate-900 p-2 text-xs text-slate-100">
            <code>{finding.fix_command}</code>
          </pre>
        )}
      </div>
    </div>
  );
}
