import { useCallback, useEffect, useState } from "react";
import {
  createTask,
  deleteTask,
  fetchCategories,
  fetchTasks,
  patchTaskCompleted,
} from "../api/tasksApi";
import type { Category, TaskCreatePayload, TaskItem } from "../types/task";

export type AsyncStatus = "loading" | "ready" | "error";

export interface UseTasksResult {
  tasks: TaskItem[];
  categories: Category[];
  status: AsyncStatus;
  errorMessage: string | null;
  simulateApiDown: boolean;
  setSimulateApiDown: (value: boolean) => void;
  reload: () => Promise<void>;
  addTask: (payload: TaskCreatePayload) => Promise<void>;
  toggleTask: (taskId: number, completed: boolean) => Promise<void>;
  removeTask: (taskId: number) => Promise<void>;
}

export function useTasks(): UseTasksResult {
  const [tasks, setTasks] = useState<TaskItem[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [status, setStatus] = useState<AsyncStatus>("loading");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [simulateApiDown, setSimulateApiDown] = useState(false);

  const loadAll = useCallback(
    async (signal?: AbortSignal) => {
      setStatus("loading");
      setErrorMessage(null);

      if (simulateApiDown) {
        setTasks([]);
        setStatus("error");
        setErrorMessage(
          "Simulated API outage: Unable to reach FastAPI /tasks backend (CORS or network error)."
        );
        return;
      }

      try {
        const [taskList, categoryList] = await Promise.all([
          fetchTasks(signal),
          fetchCategories(signal),
        ]);
        setTasks(taskList);
        setCategories(categoryList);
        setStatus("ready");
      } catch (err) {
        if (err instanceof DOMException && err.name === "AbortError") {
          return;
        }
        const message =
          err instanceof Error
            ? err.message
            : "Failed to connect to FastAPI /tasks backend.";
        setTasks([]);
        setStatus("error");
        setErrorMessage(
          `${message} Ensure the FastAPI server on port 8001 is running with CORSMiddleware enabled.`
        );
      }
    },
    [simulateApiDown]
  );

  useEffect(() => {
    const controller = new AbortController();
    void loadAll(controller.signal);
    return () => controller.abort();
  }, [loadAll]);

  const addTask = useCallback(async (payload: TaskCreatePayload) => {
    const created = await createTask(payload);
    setTasks((prev) => [...prev, created]);
  }, []);

  const toggleTask = useCallback(async (taskId: number, completed: boolean) => {
    const updated = await patchTaskCompleted(taskId, completed);
    setTasks((prev) =>
      prev.map((item) => (item.id === taskId ? updated : item))
    );
  }, []);

  const removeTask = useCallback(async (taskId: number) => {
    await deleteTask(taskId);
    setTasks((prev) => prev.filter((item) => item.id !== taskId));
  }, []);

  return {
    tasks,
    categories,
    status,
    errorMessage,
    simulateApiDown,
    setSimulateApiDown,
    reload: () => loadAll(),
    addTask,
    toggleTask,
    removeTask,
  };
}
