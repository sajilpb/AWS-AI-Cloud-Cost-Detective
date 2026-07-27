import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { fetchScan } from "../api/scans";
import { FindingCard } from "../components/FindingCard";
import type { Scan } from "../types";

export function ReportPage() {
  const { scanId } = useParams<{ scanId: string }>();
  const [scan, setScan] = useState<Scan | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!scanId) return;
    fetchScan(scanId)
      .then(setScan)
      .catch(() => setError("Could not load this scan."));
  }, [scanId]);

  if (error) {
    return <p className="mx-auto mt-10 max-w-2xl text-sm text-red-600">{error}</p>;
  }

  if (!scan) {
    return <p className="mx-auto mt-10 max-w-2xl text-sm text-slate-500">Loading report…</p>;
  }

  if (scan.status === "failed") {
    return (
      <div className="mx-auto mt-10 max-w-2xl rounded-lg border border-red-200 bg-red-50 p-6">
        <h1 className="text-lg font-semibold text-red-800">Scan failed</h1>
        <p className="mt-2 text-sm text-red-700">{scan.error}</p>
      </div>
    );
  }

  const report = scan.report;

  return (
    <div className="mx-auto mt-10 max-w-3xl space-y-6 px-4">
      <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="text-lg font-semibold text-slate-900">{scan.resource_group}</h1>
        <p className="text-sm text-slate-500">{new Date(scan.created_at).toLocaleString()}</p>
        {report && (
          <div className="mt-4 flex gap-6">
            <div>
              <p className="text-2xl font-semibold text-slate-900">{report.summary.resource_count}</p>
              <p className="text-xs text-slate-500">resources scanned</p>
            </div>
            <div>
              <p className="text-2xl font-semibold text-emerald-700">
                ${report.summary.estimated_monthly_savings_usd.toFixed(2)}
              </p>
              <p className="text-xs text-slate-500">estimated savings / mo</p>
            </div>
            <div>
              <p className="text-2xl font-semibold text-slate-900">{report.findings.length}</p>
              <p className="text-xs text-slate-500">findings</p>
            </div>
          </div>
        )}
      </div>

      {report && report.findings.length === 0 && (
        <p className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">
          No issues found — this Resource Group looks well-optimized.
        </p>
      )}

      <div className="space-y-3">
        {report?.findings.map((finding, index) => <FindingCard key={index} finding={finding} />)}
      </div>
    </div>
  );
}
