import { useCallback, useEffect, useState } from "react";
import { addMovement, createItem, getItems, getLowStock, login, type Item, type LowStockRow } from "./api";
import LoginForm from "./components/LoginForm";
import ItemTable from "./components/ItemTable";
import NewItemForm from "./components/NewItemForm";
import LowStockPanel from "./components/LowStockPanel";

export default function App() {
  const [token, setToken] = useState<string>("");
  const [items, setItems] = useState<Item[]>([]);
  const [lowStock, setLowStock] = useState<LowStockRow[]>([]);
  const [error, setError] = useState<string>("");
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(
    async (activeToken: string) => {
      try {
        const [nextItems, nextLow] = await Promise.all([getItems(activeToken), getLowStock(activeToken)]);
        setItems(nextItems);
        setLowStock(nextLow);
        setError("");
      } catch (err) {
        setError(err instanceof Error ? err.message : "Could not load data");
      }
    },
    []
  );

  useEffect(() => {
    if (token) void refresh(token);
  }, [token, refresh]);

  async function handleLogin(email: string, password: string) {
    setBusy(true);
    try {
      setToken(await login(email, password));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setBusy(false);
    }
  }

  async function handleCreateItem(payload: { sku: string; name: string; unit: string; reorder_level: number }) {
    if (!token) return;
    setBusy(true);
    try {
      await createItem(token, payload);
      await refresh(token);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create item");
    } finally {
      setBusy(false);
    }
  }

  async function handleMovement(itemId: number, delta: number, reason: string) {
    if (!token) return;
    setBusy(true);
    try {
      await addMovement(token, itemId, { delta, reason });
      await refresh(token);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save movement");
    } finally {
      setBusy(false);
    }
  }

  if (!token) {
    return (
      <main>
        <h1>Stockroom</h1>
        <p className="subtitle">Inventory and stock movement tracker</p>
        {error && <p className="error">{error}</p>}
        <LoginForm onSubmit={handleLogin} busy={busy} />
        <p className="muted">Sign in with an account created through the API at /auth/register.</p>
      </main>
    );
  }

  return (
    <main>
      <h1>Stockroom</h1>
      <p className="subtitle">Inventory and stock movement tracker</p>
      {error && <p className="error">{error}</p>}
      <LowStockPanel rows={lowStock} />
      <ItemTable items={items} onMovement={handleMovement} busy={busy} />
      <NewItemForm onCreate={handleCreateItem} busy={busy} />
    </main>
  );
}
