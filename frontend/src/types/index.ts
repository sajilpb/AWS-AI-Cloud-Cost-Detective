export interface User {
  id: string;
  email: string;
  created_at: string;
}

export interface ResourceGroup {
  name: string;
  description: string | null;
}

export type IssueType = "over_provisioned" | "unused" | "misconfigured" | "storage_logging";
export type Severity = "low" | "medium" | "high";

export interface Finding {
  resource_id: string;
  resource_type: string;
  resource_name: string;
  issue_type: IssueType;
  severity: Severity;
  description: string;
  estimated_monthly_savings_usd: number | null;
  suggested_fix: string;
  fix_command: string | null;
}

export interface ScanReport {
  summary: {
    resource_count: number;
    estimated_monthly_savings_usd: number;
  };
  findings: Finding[];
}

export type ScanStatus = "pending" | "running" | "complete" | "failed";

export interface Scan {
  id: string;
  resource_group: string;
  status: ScanStatus;
  error: string | null;
  report: ScanReport | null;
  created_at: string;
}

export interface ProgressEvent {
  stage: "fetching" | "enriching" | "analyzing" | "saving" | "complete" | "failed";
  message?: string;
  scan_id?: string;
}
