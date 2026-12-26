import { useEffect, useRef, useState } from "react";
import { request } from "./api";
import type { Definition } from "./catalog";

export type Level = 1 | 2 | 3 | 4 | 5;
export const levels: Record<Level, string> = {
  1: "Beginner", 2: "Basic", 3: "Intermediate", 4: "Advanced", 5: "Expert",
};

interface Comparison {
  required_level: Level;
  is_required: boolean;
  importance: "high" | "medium" | "low";
  gap: number | null;
  priority: "unassessed" | "high" | "medium" | "low" | "optional" | "met";
  reason: string;
}

export interface ProfileSkill {
  skill: Definition;
  current_level: Level | null;
  evidence_source: "self_report" | null;
  version: number;
  created_at: string | null;
  updated_at: string | null;
  comparison: Comparison | null;
}

interface Profile {
  target_role: Definition | null;
  skills: ProfileSkill[];
}

export interface Revision {
  version: number;
  level: Level | null;
  source: "self_report";
  recorded_at: string;
}

export function historyFor(id: string) {
  return request<Revision[]>(`/profile/skills/${id}/history`);
}

function validate(profile: Profile) {
  if (!Array.isArray(profile?.skills) || profile.skills.some((item) =>
    !item?.skill?.id || !Number.isInteger(item.version) ||
    (item.current_level !== null && !levels[item.current_level]))) {
    throw new Error("Unexpected profile response. Check the local API version.");
  }
  return profile;
}

export function useProfile(targetId: string | null) {
  const [profile, setProfile] = useState<Profile>();
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  const [saving, setSaving] = useState<string>();
  const [notice, setNotice] = useState("");
  const generation = useRef(0);

  useEffect(() => {
    const current = ++generation.current;
    setError("");
    setProfile(undefined);
    setNotice("");
    setSaving(undefined);
    request<Profile>("/profile").then(validate).then((data) => {
      if (generation.current === current) setProfile(data);
    }).catch((err) => {
      if (generation.current === current) setError(err.message);
    });
    return () => { generation.current = current + 1; };
  }, [targetId, attempt]);

  async function save(item: ProfileSkill, level: Level | null) {
    if (saving) return;
    const current = generation.current;
    setSaving(item.skill.id);
    setNotice("");
    try {
      const updated = validate(await request<Profile>(`/profile/skills/${item.skill.id}`, "PUT", {
        level, expected_version: item.version,
      }));
      if (generation.current !== current) return;
      setProfile(updated);
      setNotice(`${item.skill.name} saved. History updated.`);
    } finally {
      if (generation.current === current) setSaving(undefined);
    }
  }

  return { profile, error, saving, notice, save, reload: () => setAttempt((n) => n + 1) };
}
