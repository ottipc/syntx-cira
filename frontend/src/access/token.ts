// S₁.2 01.1 — owner token in volatile memory (optionally sessionStorage for the tab); never in URLs, localStorage or
// logs (v1.1 05.3, INV-17). Shared by the S₀ client (S₀ writes need the owner once a token is configured, ADR-S1-02)
// and the S₁ client.
const KEY = "cira.owner";
let token: string | null = null;
const listeners = new Set<() => void>();

function storage(): Storage | null {
  try {
    return typeof window !== "undefined" ? window.sessionStorage : null;
  } catch {
    return null;
  }
}

export function getToken(): string | null {
  if (token === null) {
    const s = storage()?.getItem(KEY) ?? null;
    token = s && s.length ? s : null;
  }
  return token;
}

export function setToken(value: string | null, remember = true): void {
  const v = value && value.trim().length ? value.trim() : null;
  token = v;
  const s = storage();
  if (s) {
    if (v && remember) s.setItem(KEY, v);
    else s.removeItem(KEY);
  }
  for (const l of listeners) l();
}

export function subscribeToken(l: () => void): () => void {
  listeners.add(l);
  return () => void listeners.delete(l);
}

/** Authorization header for the local API, or nothing. */
export function authHeader(): Record<string, string> {
  const t = getToken();
  return t ? { Authorization: `Bearer ${t}` } : {};
}
