/**
 * Backend API client.
 */

// In dev, hit backend directly. In prod, same origin.
const isDev = window.location.port === "5173";
const BASE = isDev ? "http://localhost:8000" : "";

async function apiFetch(path: string, options: RequestInit = {}): Promise<Response> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> || {}),
  };
  return fetch(`${BASE}${path}`, { ...options, headers });
}

export async function getEphemeralToken(): Promise<{ token: string }> {
  const resp = await apiFetch("/api/token");
  if (!resp.ok) throw new Error(`Token fetch failed: ${resp.status}`);
  return resp.json();
}

export async function getGameState() {
  const resp = await apiFetch("/api/game/state");
  if (!resp.ok) throw new Error(`State fetch failed: ${resp.status}`);
  return resp.json();
}

export async function triggerMyTurn(gameState?: unknown, question?: string) {
  const resp = await apiFetch("/api/game/my-turn", {
    method: "POST",
    body: JSON.stringify({ game_state: gameState, question }),
  });
  if (!resp.ok) throw new Error(`My turn failed: ${resp.status}`);
  return resp.json();
}

export async function resetGame() {
  return apiFetch("/api/game/reset", { method: "POST" });
}

export async function newHand() {
  return apiFetch("/api/game/new-hand", { method: "POST" });
}

export async function dealRound() {
  return apiFetch("/api/game/deal", { method: "POST" });
}

export async function getPlayers() {
  const resp = await apiFetch("/api/players/");
  if (!resp.ok) throw new Error(`Players fetch failed: ${resp.status}`);
  return resp.json();
}

export async function addPlayerNote(name: string, text: string) {
  return apiFetch(`/api/players/${encodeURIComponent(name)}/note`, {
    method: "POST",
    body: JSON.stringify({ text }),
  });
}
