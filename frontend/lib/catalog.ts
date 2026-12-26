import { useEffect, useState } from "react";
import { request } from "./api";

export interface Definition {
  id: string;
  name: string;
  category: string;
  description: string;
  source: "curated_example";
}

export type Role = Definition;

interface Requirement {
  skill: Definition;
  importance: "high" | "medium" | "low";
  proficiency_level: "foundation" | "working" | "advanced";
  is_required: boolean;
}

function useCollection<T>(path: string | null) {
  const [attempt, setAttempt] = useState(0);
  const [result, setResult] = useState<{ path: string; data?: T[]; error?: string }>();

  useEffect(() => {
    if (!path) return;
    let live = true;
    request<T[]>(path).then((data) => {
      if (!Array.isArray(data)) throw new Error("Unexpected catalog response. Check the API address.");
      if (live) setResult({ path, data });
    }).catch((error) => {
      if (live) setResult({ path, error: error.message });
    });
    return () => { live = false; };
  }, [path, attempt]);

  function retry() {
    setResult(undefined);
    setAttempt((value) => value + 1);
  }
  // Never show the previous role's skills under a newly selected title.
  const current = result?.path === path ? result : undefined;
  return { data: current?.data, error: current?.error, retry };
}

export function useCatalog(targetId?: string | null) {
  const roles = useCollection<Role>("/roles");
  const [choice, choose] = useState<string>();
  const selected = roles.data?.find(({ id }) => id === (choice ?? targetId)) ?? roles.data?.[0];
  const skills = useCollection<Requirement>(selected ? `/roles/${selected.id}/skills` : null);
  return { roles, selected, skills, choose };
}
