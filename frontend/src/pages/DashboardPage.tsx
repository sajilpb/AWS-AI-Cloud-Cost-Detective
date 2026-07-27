import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { fetchResourceGroups } from "../api/resourceGroups";
import { createScan, fetchScans } from "../api/scans";
import type { ResourceGroup, Scan } from "../types";

export function DashboardPage() {
  const navigate = useNavigate();
  const [groups, setGroups] = useState<ResourceGroup[]>([]);
  const [selectedGroup, setSelectedGroup] = useState("");
  const [scans, setScans] = useState<Scan[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [starting, setStarting] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const [groupsResult, scansResult] = await Promise.all([fetchResourceGroups(), fetchScans()]);
        setGroups(groupsResult);
        setSelectedGroup(groupsResult[0]?.name ?? "");
        setScans(scansResult);
      } catch {
        setLoadError(
          "Couldn't load AWS Resource Groups. Confirm the backend has a working AWS CLI session (`aws configure`).",
        );
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const handleStartScan = async () => {
    if (!selectedGroup) return;
    setStarting(true);
    try {
      const scan = await createScan(selectedGroup);
      navigate(`/scans/${scan.id}`);
    } finally {
      setStarting(false);
    }
  };

  return (
    <div className="mx-auto mt-10 max-w-3xl space-y-8 px-4">
      <section className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="text-lg font-semibold text-slate-900">Start a cost scan</h1>
        <p className="mt-1 text-sm text-slate-500">
          Pick an AWS Resource Group to scan for over-provisioning, unused resources, and cost
          misconfigurations.
        </p>

        {loading ? (
          <p className="mt-4 text-sm text-slate-500">Loading resource groups…</p>
        ) : loadError ? (
          <p className="mt-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {loadError}
          </p>
        ) : groups.length === 0 ? (
          <p className="mt-4 text-sm text-slate-500">
            No AWS Resource Groups found. Create one in the AWS Console, or via the AWS CLI.
          </p>
        ) : (
          <div className="mt-4 flex flex-wrap items-center gap-3">
            <select
              value={selectedGroup}
              onChange={(event) => setSelectedGroup(event.target.value)}
              className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            >
              {groups.map((group) => (
                <option key={group.name} value={group.name}>
                  {group.name}
                </option>
              ))}
            </select>
            <button
              onClick={handleStartScan}
              disabled={starting}
              className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
            >
              {starting ? "Starting…" : "Start scan"}
            </button>
          </div>
        )}
      </section>

      <section className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">Past scans</h2>
        {scans.length === 0 ? (
          <p className="mt-2 text-sm text-slate-500">No scans yet.</p>
        ) : (
          <ul className="mt-4 divide-y divide-slate-100">
            {scans.map((scan) => (
              <li key={scan.id} className="flex items-center justify-between py-3">
                <div>
                  <Link to={`/scans/${scan.id}`} className="font-medium text-indigo-600">
                    {scan.resource_group}
                  </Link>
                  <p className="text-xs text-slate-500">{new Date(scan.created_at).toLocaleString()}</p>
                </div>
                <span className="text-xs font-medium uppercase text-slate-500">{scan.status}</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
