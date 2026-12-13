import { useState } from "react";

interface PracticeItem {
  id: string;
  label: string;
  done: boolean;
}

interface PracticeListProps {
  items: PracticeItem[];
  onToggle: (id: string) => void;
}

function PracticeList({ items, onToggle }: PracticeListProps) {
  return (
    <ul className="practice-list">
      {items.map((item) => (
        <li key={item.id} className="practice-item">
          <label htmlFor={`practice-${item.id}`} className="checkbox-label">
            <input
              id={`practice-${item.id}`}
              type="checkbox"
              checked={item.done}
              onChange={() => onToggle(item.id)}
            />
            <span className={item.done ? "line-through" : undefined}>
              {item.label}
            </span>
          </label>
        </li>
      ))}
    </ul>
  );
}

interface StateCounterDemoProps {
  initialStep?: number;
}

export function StateCounterDemo({ initialStep = 1 }: StateCounterDemoProps) {
  const [count, setCount] = useState<number>(0);
  const [step, setStep] = useState<number>(initialStep);
  const [newLabel, setNewLabel] = useState<string>("");
  const [items, setItems] = useState<PracticeItem[]>([
    { id: "rf-1", label: "Build functional components with JSX & props", done: true },
    { id: "rf-2", label: "Manage component state with useState", done: true },
    { id: "rf-3", label: "Render lists using stable key props (no DOM API)", done: false },
  ]);

  const handleAddItem = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const cleaned = newLabel.trim();
    if (!cleaned) return;
    setItems((prev) => [
      ...prev,
      { id: `rf-${Date.now()}`, label: cleaned, done: false },
    ]);
    setNewLabel("");
  };

  const handleToggleItem = (id: string) => {
    setItems((prev) =>
      prev.map((item) =>
        item.id === id ? { ...item, done: !item.done } : item
      )
    );
  };

  return (
    <section className="card" aria-labelledby="fundamentals-heading">
      <div className="section-header">
        <div>
          <h2 id="fundamentals-heading">Row 109 — React 19 Fundamentals</h2>
          <p className="muted">
            Controlled state, typed props, and keyed lists with zero direct DOM manipulation.
          </p>
        </div>
        <span className="pill">Completed: {items.filter((i) => i.done).length}/{items.length}</span>
      </div>

      <div className="fundamentals-grid">
        <div className="subpanel">
          <h3>Interactive Counter (Props + useState)</h3>
          <p className="counter-value" aria-live="polite">
            Count: <strong>{count}</strong>
          </p>
          <div className="field-inline">
            <label htmlFor="counter-step">Step Size</label>
            <input
              id="counter-step"
              type="number"
              min={1}
              max={10}
              value={step}
              onChange={(e) => setStep(Math.max(1, Number(e.target.value) || 1))}
            />
          </div>
          <div className="button-row">
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setCount((c) => Math.max(0, c - step))}
            >
              Decrease (-{step})
            </button>
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => setCount((c) => c + step)}
            >
              Increase (+{step})
            </button>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={() => setCount(0)}
            >
              Reset
            </button>
          </div>
        </div>

        <div className="subpanel">
          <h3>Props-Driven Keyed Checklist</h3>
          <form onSubmit={handleAddItem} className="inline-form">
            <label htmlFor="practice-item-input" className="sr-only">
              Add React practice item
            </label>
            <input
              id="practice-item-input"
              type="text"
              value={newLabel}
              onChange={(e) => setNewLabel(e.target.value)}
              placeholder="Add checklist item..."
            />
            <button type="submit" className="btn btn-primary">
              Add Item
            </button>
          </form>
          <PracticeList items={items} onToggle={handleToggleItem} />
        </div>
      </div>
    </section>
  );
}
