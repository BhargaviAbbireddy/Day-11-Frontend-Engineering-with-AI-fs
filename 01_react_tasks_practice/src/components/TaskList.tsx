import type { TaskItem } from "../types/task";
import { TaskCard } from "./TaskCard";

interface TaskListProps {
  tasks: TaskItem[];
  onToggle: (taskId: number, completed: boolean) => void;
  onDelete: (taskId: number) => void;
}

export function TaskList({ tasks, onToggle, onDelete }: TaskListProps) {
  if (tasks.length === 0) {
    return (
      <div className="state-box state-empty" role="status">
        <h3>No tasks match the current view</h3>
        <p>
          Add a task using the form above or adjust your search and filter criteria.
        </p>
      </div>
    );
  }

  return (
    <ul className="task-card-list">
      {tasks.map((task) => (
        <li key={task.id}>
          <TaskCard task={task} onToggle={onToggle} onDelete={onDelete} />
        </li>
      ))}
    </ul>
  );
}
