import { apiClient } from "./client";
import type { ResourceGroup } from "../types";

export async function fetchResourceGroups(): Promise<ResourceGroup[]> {
  const { data } = await apiClient.get<ResourceGroup[]>("/api/resource-groups");
  return data;
}
