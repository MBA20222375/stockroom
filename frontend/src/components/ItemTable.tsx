import { useState } from "react";
import type { Item } from "../api";

type Props = {
  items: Item[];
  busy: boolean;
  onMovement: (itemId: number, delta: number, reason: string) => void;
};

export default function ItemTable({ items, busy, onMovement }: Props) {
  const [selected, setSelected] = useState<number | null>(null);
  const [delta, setDelta] = useState("1");
  const [reason, setReason] = useState("");

  return (
    <section>
      <h2>Items</h2>
      {items.length === 0 ? (
        <p className="muted">No items yet. Add the first one below.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>SKU</th>
              <th>Name</th>
              <th>On hand</th>
              <th>Reorder at</th>
              <th>Movement</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{item.sku}</td>
                <td>{item.name}</td>
                <td className={item.quantity <= item.reorder_level ? "low" : undefined}>
                  {item.quantity} {item.unit}
                </td>
                <td>{item.reorder_level}</td>
                <td>
                  {selected === item.id ? (
                    <form
                      onSubmit={(event) => {
                        event.preventDefault();
                        const value = Number(delta);
                        if (!Number.isFinite(value) || value === 0) return;
                        onMovement(item.id, value, reason);
                        setSelected(null);
                        setDelta("1");
                        setReason("");
                      }}
                    >
                      <input
                        type="number"
                        value={delta}
                        onChange={(event) => setDelta(event.target.value)}
                        style={{ width: 90 }}
                      />
                      <input
                        placeholder="Reason"
                        value={reason}
                        onChange={(event) => setReason(event.target.value)}
                      />
                      <button type="submit" disabled={busy}>
                        Save
                      </button>
                    </form>
                  ) : (
                    <button type="button" onClick={() => setSelected(item.id)}>
                      Add movement
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
