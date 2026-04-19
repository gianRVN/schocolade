export const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:9100';
export const DEFAULT_OFFSET = 0;
export const DEFAULT_LIMIT = 100;

export async function handleError(response: Response) {
  const body = await response.json().catch(() => null);
  return {
    status: response.status,
    message: body?.message ?? body?.detail ?? response.statusText,
  };
}

export async function post(path: string, body?: unknown) {
  const response = await fetch(`${BASE_URL}${path}`, {
    method: 'POST',
    headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    throw await handleError(response);
  }

  return response.json();
}
