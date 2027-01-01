export type Item = {
  id: number;
  sku: string;
  name: string;
  unit: string;
  quantity: number;
  reorder_level: number;
};

export type LowStockRow = {
  sku: string;
  name: string;
  quantity: number;
  reorder_level: number;
};

const BASE = "/api";

async function request<T>(path: string, init: RequestInit = {}, token?: string): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(`${BASE}${path}`, { ...init, headers: { ...headers, ...(init.headers ?? {}) } });
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    throw new Error((detail as { detail?: string }).detail ?? `Request failed: ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function login(email: string, password: string): Promise<string> {
  const data = await request<{ access_token: string }>("/auth/token", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  return data.access_token;
}

export function getItems(token: string): Promise<Item[]> {
  return request<Item[]>("/items", {}, token);
}

export function getLowStock(token: string): Promise<LowStockRow[]> {
  return request<LowStockRow[]>("/reports/low-stock", {}, token);
}

export function createItem(
  token: string,
  payload: { sku: string; name: string; unit: string; reorder_level: number }
): Promise<Item> {
  return request<Item>("/items", { method: "POST", body: JSON.stringify(payload) }, token);
}

export function addMovement(
  token: string,
  itemId: number,
  payload: { delta: number; reason: string }
): Promise<{ id: number }> {
  return request(`/items/${itemId}/movements`, { method: "POST", body: JSON.stringify(payload) }, token);
}
