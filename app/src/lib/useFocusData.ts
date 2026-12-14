import { useFocusEffect } from "expo-router";
import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Loads data each time the screen comes into focus and whenever `key` changes,
 * so lists stay fresh after edits on another screen. A null loader does nothing.
 */
export function useFocusData<T>(load: (() => Promise<T>) | null, key: string | number | null) {
  const [data, setData] = useState<T | undefined>(undefined);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const loadRef = useRef(load);
  useEffect(() => {
    loadRef.current = load;
  });
  const keyRef = useRef(key);

  const reload = useCallback(async () => {
    const fn = loadRef.current;
    if (!fn) return;
    setLoading(true);
    try {
      setData(await fn());
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      if (keyRef.current !== key) {
        keyRef.current = key;
        setData(undefined);
      }
      void reload();
    }, [reload, key]),
  );

  return { data, error, loading, reload, setData };
}
