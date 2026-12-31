// Resolves to { ok, status, data }. data.message is always set when ok is false.
export async function api(path, body, method = "POST") {
  try {
    const response = await fetch(`/api/${path}`, body === undefined ? undefined : {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok && !data.message) {
      data.message = "Something went wrong. Please try again later.";
    }
    return { ok: response.ok, status: response.status, data };
  } catch {
    const message = "Could not reach the server. Check your connection and try again.";
    return { ok: false, status: 0, data: { message } };
  }
}
