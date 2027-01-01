import { useState } from "react";

type Props = {
  busy: boolean;
  onCreate: (payload: { sku: string; name: string; unit: string; reorder_level: number }) => void;
};

export default function NewItemForm({ busy, onCreate }: Props) {
  const [sku, setSku] = useState("");
  const [name, setName] = useState("");
  const [unit, setUnit] = useState("pcs");
  const [reorderLevel, setReorderLevel] = useState("0");

  return (
    <section>
      <h2>New item</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          onCreate({ sku, name, unit, reorder_level: Number(reorderLevel) || 0 });
          setSku("");
          setName("");
          setReorderLevel("0");
        }}
      >
        <input required placeholder="SKU" value={sku} onChange={(event) => setSku(event.target.value)} />
        <input required placeholder="Name" value={name} onChange={(event) => setName(event.target.value)} />
        <input placeholder="Unit" value={unit} onChange={(event) => setUnit(event.target.value)} />
        <input
          type="number"
          min={0}
          placeholder="Reorder level"
          value={reorderLevel}
          onChange={(event) => setReorderLevel(event.target.value)}
          style={{ width: 130 }}
        />
        <button type="submit" disabled={busy}>
          Create item
        </button>
      </form>
    </section>
  );
}
