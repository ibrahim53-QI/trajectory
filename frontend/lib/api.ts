const base = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

function apiOrigin() {
  try {
    const url = new URL(base);
    if (["http:", "https:"].includes(url.protocol) && url.pathname === "/" &&
        !url.username && !url.password && !url.search && !url.hash) return url.origin;
  } catch { /* Show a configuration error without echoing the supplied value. */ }
  throw new Error("Set NEXT_PUBLIC_API_BASE_URL to the API origin and restart or rebuild the frontend.");
}

export async function request<T>(
  path: string,
  method: "GET" | "POST" | "PUT" | "PATCH" | "DELETE" = "GET",
  body?: object,
): Promise<T> {
  const origin = apiOrigin();
  const signal = AbortSignal.timeout(15000);
  let response: Response;
  let data;
  try {
    response = await fetch(origin + "/api/v1" + path, {
      method, signal, cache: "no-store",
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
    if (response.status === 204) return undefined as T;
    data = await response.json();
  } catch (error) {
    if (signal.aborted) throw new Error("The local API timed out. Refresh to check saved changes before retrying.");
    if (error instanceof SyntaxError) throw new Error("Unexpected API response. Check the API address.");
    throw new Error("Could not reach the local API. Check the server and allowed browser origin, then retry.");
  }
  if (response.status === 503) {
    throw new Error("Database unavailable. Check Docker Desktop, PostgreSQL and migrations, then retry.");
  }
  if (!response.ok) {
    throw new Error(typeof data?.detail === "string" ? data.detail : "Request failed. Please try again.");
  }
  return data;
}
