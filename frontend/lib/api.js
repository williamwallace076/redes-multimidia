const backendBase = (process.env.NEXT_PUBLIC_BACKEND_URL || "http://127.0.0.1:8080")
  .replace(/\/$/, "");

export async function readBackendConfig() {
  const response = await fetch(`${backendBase}/api/config`, { cache: "no-store" });
  if (!response.ok) throw new Error(`API Python respondeu HTTP ${response.status}`);
  return response.json();
}

export function createDemoSocket() {
  const url = new URL(`${backendBase}/ws/demo`);
  url.protocol = url.protocol === "https:" ? "wss:" : "ws:";
  return new WebSocket(url);
}
