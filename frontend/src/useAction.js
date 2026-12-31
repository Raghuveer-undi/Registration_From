import { useState } from "react";
import { api } from "./api";

// Runs a single request from a button. run resolves to true when it worked.
export function useAction() {
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  async function run(path, body, method) {
    setBusy(true);
    setMessage("");
    const { ok, data } = await api(path, body, method);
    setBusy(false);
    if (!ok) {
      setMessage(data.message);
    }
    return ok;
  }

  return { run, busy, message };
}
