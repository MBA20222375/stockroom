import type { LowStockRow } from "../api";

export default function LowStockPanel({ rows }: { rows: LowStockRow[] }) {
  return (
    <section>
      <h2>Low stock</h2>
      {rows.length === 0 ? (
        <p className="muted">Everything is above its reorder level.</p>
      ) : (
        <ul>
          {rows.map((row) => (
            <li key={row.sku}>
              <strong>{row.sku}</strong> — {row.name}: {row.quantity} on hand (reorder at {row.reorder_level})
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
