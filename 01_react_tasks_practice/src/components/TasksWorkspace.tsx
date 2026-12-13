import { useCallback, useMemo, useState } from "react";
import { useTasks } from "../hooks/useTasks";
import type { CompletionFilter, TaskPriority } from "../types/task";
import { TaskAddForm } from "./TaskAddForm";
import { TaskFilterBar } from "./TaskFilterBar";
import { TaskList } from "./TaskList";

interface TasksWorkspaceProps {
  tasksHook: ReturnType<typeof useTasks>;
}

export function TasksWorkspace({ tasksHook }: TasksWorkspaceProps) {
  const {
    tasks,
    categories,
    status,
    errorMessage,
    simulateApiDown,
    setSimulateApiDown,
    reload,
    addTask,
    toggleTask,
    removeTask,
  } = tasksHook;

  const [search, setSearch] = useState("");
  const [priorityFilter, setPriorityFilter] = useState<"all" | TaskPriority>("all");
  const [completionFilter, setCompletionFilter] = useState<CompletionFilter>("all");
  const [actionError, setActionError] = useState<string | null>(null);

  const filteredTasks = useMemo(() => {
    const query = search.trim().toLowerCase();
    return tasks.filter((task) => {
      if (priorityFilter !== "all" && task.priority !== priorityFilter) return false;
      if (completionFilter === "completed" && !task.completed) return false;
      if (completionFilter === "pending" && task.completed) return false;
      if (query) {
        const hay = `${task.title} ${task.description ?? ""} ${task.category?.name ?? ""}`.toLowerCase();
        if (!hay.includes(query)) return false;
      }
      return true;
    });
  }, [tasks, search, priorityFilter, completionFilter]);

  const handleToggle = useCallback(
    async (taskId: number, completed: boolean) => {
      setActionError(null);
      try {
        await toggleTask(taskId, completed);
      } catch (err) {
        setActionError(err instanceof Error ? err.message : "Failed to update task.");
      }
    },
    [toggleTask]
  );

  const handleDelete = useCallback(
    async (taskId: number) => {
      setActionError(null);
      try {
        await removeTask(taskId);
      } catch (err) {
        setActionError(err instanceof Error ? err.message : "Failed to delete task.");
      }
    },
    [removeTask]
  );

  const handleResetFilters = useCallback(() => {
    setSearch("");
    setPriorityFilter("all");
    setCompletionFilter("all");
  }, []);

  return (
    <section className="card" aria-labelledby="api-tasks-heading">
      <div className="section-header">
        <div>
          <h2 id="api-tasks-heading">
            Rows 110–111 — Connected /tasks UI &amp; Reviewed Components
          </h2>
          <p className="muted">
            Loads <code>/tasks</code> in <code>useEffect</code>, handles CORS with{" "}
            <code>http://localhost:5173</code>, and displays Loading, Empty, and Error states.
          </p>
        </div>
        <span className="pill">
          API Status: {status === "loading" ? "Loading" : status === "error" ? "Offline / Error" : "Connected"}
        </span>
      </div>

      <TaskAddForm categories={categories} disabled={status === "error"} onCreate={addTask} />

      <TaskFilterBar
        search={search}
        priority={priorityFilter}
        completion={completionFilter}
        totalCount={tasks.length}
        visibleCount={filteredTasks.length}
        onSearchChange={setSearch}
        onPriorityChange={setPriorityFilter}
        onCompletionChange={setCompletionFilter}
        onReset={handleResetFilters}
      />

      {actionError && (
        <div className="state-box state-error" role="alert">
          <p>{actionError}</p>
        </div>
      )}

      {status === "loading" && (
        <div className="state-box state-loading" role="status" aria-live="polite">
          <p>Loading tasks from FastAPI backend...</p>
        </div>
      )}

      {status === "error" && (
        <div className="state-box state-error" role="alert">
          <h3>Unable to load /tasks from API</h3>
          <p>{errorMessage}</p>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => (simulateApiDown ? setSimulateApiDown(false) : void reload())}
          >
            Retry Connection
          </button>
        </div>
      )}

      {status === "ready" && (
        <TaskList tasks={filteredTasks} onToggle={handleToggle} onDelete={handleDelete} />
      )}
    </section>
  );
}
