import { request } from "./api";

export type GoalStatus = "active" | "paused" | "completed" | "archived";

export interface GoalFields {
  title: string;
  target_role: string;
  target_role_id: string | null;
  weekly_hours: number;
  target_date: string;
  description: string | null;
}

export interface Goal extends GoalFields {
  id: string;
  status: GoalStatus;
  created_at: string;
  updated_at: string;
}

const path = "/goals";

export async function listGoals(): Promise<Goal[]> {
  const items = await request<Goal[]>(path);
  if (!Array.isArray(items) || items.some((item) => typeof item?.id !== "string")) {
    throw new Error("Unexpected goals response. Check the API address and version.");
  }
  return items;
}

export function deleteGoal(id: string): Promise<void> {
  return request(path + "/" + id, "DELETE");
}

export function createGoal(fields: GoalFields): Promise<Goal> {
  return request(path, "POST", fields);
}

export function updateGoal(id: string, changes: Partial<GoalFields> & { status?: GoalStatus }): Promise<Goal> {
  return request(path + "/" + id, "PATCH", changes);
}
