import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import type { Profile } from "../api/types";

interface ProfileState {
  profiles: Profile[];
  active: Profile | null;
  loading: boolean;
  error: string | null;
  select: (id: number) => void;
  refresh: () => Promise<void>;
}

const ProfileContext = createContext<ProfileState | null>(null);

/** Holds the profile the caregiver is working on, so every tab shows the same person. */
export function ProfileProvider({ children }: { children: React.ReactNode }) {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const list = await api.listProfiles();
      setProfiles(list);
      setActiveId((id) => (id !== null && list.some((p) => p.id === id) ? id : (list[0]?.id ?? null)));
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }, []);

  useEffect(() => {
    let cancelled = false;
    api
      .listProfiles()
      .then((list) => {
        if (cancelled) return;
        setProfiles(list);
        setActiveId(list[0]?.id ?? null);
      })
      .catch((e: unknown) => !cancelled && setError(e instanceof Error ? e.message : String(e)))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
  }, []);

  const value = useMemo<ProfileState>(
    () => ({
      profiles,
      active: profiles.find((p) => p.id === activeId) ?? null,
      loading,
      error,
      select: setActiveId,
      refresh,
    }),
    [profiles, activeId, loading, error, refresh],
  );

  return <ProfileContext.Provider value={value}>{children}</ProfileContext.Provider>;
}

export function useProfiles(): ProfileState {
  const value = useContext(ProfileContext);
  if (!value) throw new Error("useProfiles must be used inside ProfileProvider");
  return value;
}
