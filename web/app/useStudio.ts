import { useEffect, useRef, useState } from "react";
import { bridge, Model, parse, Result, schema } from "./model";

const key = "structura:truss:1";
export function useStudio() {
  const [m, set] = useState(bridge),
    [saved, setSaved] = useState(false);
  const [issue, notify] = useState(""),
    [ready, start] = useState(false);
  const [history, remember] = useState<Model[]>([]);
  const [answer, receive] = useState<{
    model: Model;
    result: Result | { error: string };
  }>();
  const previous = useRef<string | null>(null),
    blocked = useRef(false);
  const thread = useRef<Worker | null>(null),
    version = useRef(0);
  const [offline, fail] = useState(false);
  useEffect(() => {
    try {
      const raw = localStorage.getItem(key);
      previous.current = raw;
      if (raw !== null) set(parse(raw));
    } catch {
      blocked.current = true;
      notify("storage");
    }
    start(true);
    try {
      const w = new Worker("/worker.mjs", { type: "module" });
      thread.current = w;
      w.onerror = () => fail(true);
      return () => w.terminate();
    } catch {
      fail(true);
    }
  }, []);
  useEffect(() => {
    if (!ready) return;
    const id = ++version.current;
    const w = thread.current;
    if (w) {
      w.onmessage = ({ data }) => {
        if (id === data.id) receive({ model: m, result: data.result });
      };
      w.postMessage({ id, model: m });
    }
    try {
      if (blocked.current) return;
      if (localStorage.getItem(key) !== previous.current) {
        notify("conflict");
        setSaved(false);
        return;
      }
      const raw = JSON.stringify(m);
      localStorage.setItem(key, raw);
      previous.current = raw;
      setSaved(true);
    } catch {
      setSaved(false);
    }
  }, [ready, m]);
  function change(next: Model) {
    const check = schema.safeParse(next);
    if (!check.success) {
      notify("invalid");
      return false;
    }
    blocked.current = false;
    remember((h) => [...h.slice(-29), m]);
    set(check.data);
    notify("");
    return true;
  }
  function undo() {
    if (history.length) {
      set(history.at(-1)!);
      remember(history.slice(0, -1));
      notify("");
    }
  }
  const result = answer?.model === m ? answer.result : undefined;
  return {
    m,
    change,
    undo,
    canUndo: history.length > 0,
    issue,
    notify,
    saved,
    error: offline ? "worker" : result && "error" in result ? result.error : "",
    solution: !offline && result && "u" in result ? result : undefined,
  };
}
