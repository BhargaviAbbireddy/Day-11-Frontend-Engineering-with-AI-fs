import { memo } from "react";
import type { TaskItem } from "../types/task";

interface TaskCardProps {
  task: TaskItem;
  onToggle: (taskId: number, completed: boolean) => void;
  onDelete: (taskId: number) => void;
}

export const TaskCard = memo(function TaskCard({
  task,
  onToggle,
  onDelete,
}: TaskCardProps) {
  const checkboxId = `api-task-${task.id}`;

  return (
    <article className={`task-card ${task.completed ? "task-card-done" : ""}`}>
      <div className="task-card-main">
        <div className="task-card-check">
          <input
            id={checkboxId}
            type="checkbox"
            checked={task.completed}
            onChange={(e) => onToggle(task.id, e.target.checked)}
          />
          <label htmlFor={checkboxId} className="task-card-title">
            {task.title}
          </label>
        </div>
        {task.description && (
          <p className="task-card-desc">{task.description}</p>
        )}
        <div className="task-meta">
          <span className={`badge badge-${task.priority}`}>
            Priority: {task.priority}
          </span>
          {task.category && (
            <span className="badge badge-category">
              Category: {task.category.name}
            </span>
          )}
          {task.due_date && (
            <span className="badge badge-neutral">Due: {task.due_date}</span>
          )}
        </div>
      </div>

      <button
        type="button"
        className="btn btn-danger-outline"
        aria-label={`Delete task: ${task.title}`}
        onClick={() => onDelete(task.id)}
      >
        Delete
      </button>
    </article>
  );
});
