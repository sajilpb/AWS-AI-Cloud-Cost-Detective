import { apiClient } from "./client";
import type { Scan } from "../types";

export async function createScan(resourceGroup: string): Promise<Scan> {
  const { data } = await apiClient.post<Scan>("/api/scans", { resource_group: resourceGroup });
  return data;
}

export async function fetchScans(): Promise<Scan[]> {
  const { data } = await apiClient.get<Scan[]>("/api/scans");
  return data;
}

export async function fetchScan(scanId: string): Promise<Scan> {
  const { data } = await apiClient.get<Scan>(`/api/scans/${scanId}`);
  return data;
}

export function scanProgressSocketUrl(scanId: string, token: string): string {
  return `${import.meta.env.VITE_WS_BASE_URL}/ws/scans/${scanId}?token=${encodeURIComponent(token)}`;
}
