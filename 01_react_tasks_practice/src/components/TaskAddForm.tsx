import { useRef, useState } from "react";
import type { Category, TaskCreatePayload, TaskPriority } from "../types/task";

interface TaskAddFormProps {
  categories: Category[];
  disabled: boolean;
  onCreate: (payload: TaskCreatePayload) => Promise<void>;
}

export function TaskAddForm({
  categories,
  disabled,
  onCreate,
}: TaskAddFormProps) {
  const titleInputRef = useRef<HTMLInputElement>(null);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState<TaskPriority>("medium");
  const [dueDate, setDueDate] = useState("");
  const [categoryId, setCategoryId] = useState<string>("");
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const trimmedTitle = title.trim();
    if (!trimmedTitle) {
      setFormError("Task title is required.");
      titleInputRef.current?.focus();
      return;
    }

    setFormError(null);
    setSubmitting(true);
    try {
      await onCreate({
        title: trimmedTitle,
        description: description.trim() || null,
        priority,
        due_date: dueDate || null,
        category_id: categoryId ? Number(categoryId) : null,
      });
      setTitle("");
      setDescription("");
      setPriority("medium");
      setDueDate("");
      setCategoryId("");
      titleInputRef.current?.focus();
    } catch (err) {
      setFormError(
        err instanceof Error ? err.message : "Failed to create task via API."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="task-form" noValidate>
      <div className="form-row">
        <div className="field">
          <label htmlFor="task-title">Task Title *</label>
          <input
            ref={titleInputRef}
            id="task-title"
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g., Wire /tasks with CORSMiddleware"
            aria-invalid={Boolean(formError)}
            aria-describedby={formError ? "task-form-error" : undefined}
            maxLength={120}
            required
          />
        </div>

        <div className="field">
          <label htmlFor="task-priority">Priority</label>
          <select
            id="task-priority"
            value={priority}
            onChange={(e) => setPriority(e.target.value as TaskPriority)}
          >
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
        </div>

        <div className="field">
          <label htmlFor="task-due-date">Due Date</label>
          <input
            id="task-due-date"
            type="date"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
          />
        </div>

        <div className="field">
          <label htmlFor="task-category">Category</label>
          <select
            id="task-category"
            value={categoryId}
            onChange={(e) => setCategoryId(e.target.value)}
          >
            <option value="">None</option>
            {categories.map((cat) => (
              <option key={cat.id} value={cat.id}>
                {cat.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="form-row form-row-bottom">
        <div className="field field-grow">
          <label htmlFor="task-description">Description (Optional)</label>
          <input
            id="task-description"
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Optional notes sent in POST /tasks JSON body"
            maxLength={2000}
          />
        </div>
        <button
          type="submit"
          className="btn btn-primary"
          disabled={disabled || submitting}
        >
          {submitting ? "Saving..." : "POST Task to API"}
        </button>
      </div>

      {formError && (
        <p id="task-form-error" role="alert" className="error-text">
          {formError}
        </p>
      )}
    </form>
  );
}
