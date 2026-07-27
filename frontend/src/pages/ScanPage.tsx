import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { fetchScan, scanProgressSocketUrl } from "../api/scans";
import { ProgressTracker } from "../components/ProgressTracker";
import { useAuth } from "../context/AuthContext";
import type { ProgressEvent } from "../types";

export function ScanPage() {
  const { scanId } = useParams<{ scanId: string }>();
  const { token } = useAuth();
  const navigate = useNavigate();
  const [events, setEvents] = useState<ProgressEvent[]>([]);
  const [checking, setChecking] = useState(true);
  const socketRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!scanId || !token) return;

    let cancelled = false;

    (async () => {
      // A scan that already finished (e.g. the user navigated here from history) has no more
      // events to stream — go straight to the report instead of opening a WebSocket that will
      // just sit idle.
      const scan = await fetchScan(scanId);
      if (cancelled) return;
      if (scan.status === "complete" || scan.status === "failed") {
        navigate(`/reports/${scanId}`, { replace: true });
        return;
      }

      setChecking(false);
      const socket = new WebSocket(scanProgressSocketUrl(scanId, token));
      socketRef.current = socket;

      socket.onmessage = (message) => {
        const event: ProgressEvent = JSON.parse(message.data);
        setEvents((prev) => [...prev, event]);
        if (event.stage === "complete" && event.scan_id) {
          navigate(`/reports/${event.scan_id}`);
        }
      };
    })();

    return () => {
      cancelled = true;
      socketRef.current?.close();
    };
  }, [scanId, token, navigate]);

  return (
    <div className="mx-auto mt-10 max-w-2xl rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
      <h1 className="text-lg font-semibold text-slate-900">Scanning…</h1>
      {checking ? (
        <p className="mt-4 text-sm text-slate-500">Checking scan status…</p>
      ) : (
        <div className="mt-4">
          <ProgressTracker events={events} />
        </div>
      )}
    </div>
  );
}
