import { useCallback, useEffect, useState } from "react";
import { Navigate } from "react-router";
import { api } from "./api";
import { ErrorMessage } from "./ui";

// Loads path and returns its data, or something to show until there is data.
// reload fetches again while the current data stays on screen.
export function useLoad(path) {
  const [loaded, setLoaded] = useState(null);
  const [version, setVersion] = useState(0);
  const reload = useCallback(() => setVersion((current) => current + 1), []);

  useEffect(() => {
    let current = true;
    api(path).then((result) => current && setLoaded({ path, result }));
    return () => {
      current = false;
    };
  }, [path, version]);

  if (loaded?.path !== path) {
    return { reload, waiting: <p role="status" className="py-4 text-slate-600">Loading...</p> };
  }
  const { ok, status, data } = loaded.result;
  if (status === 401) {
    return { reload, waiting: <Navigate to="/login" replace /> };
  }
  return ok ? { reload, data } : { reload, waiting: <ErrorMessage>{data.message}</ErrorMessage> };
}
