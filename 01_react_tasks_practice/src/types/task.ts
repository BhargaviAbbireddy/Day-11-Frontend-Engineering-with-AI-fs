export type TaskPriority = "low" | "medium" | "high";

export interface Category {
  id: number;
  name: string;
  description: string | null;
  created_at: string;
}

export interface TaskItem {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  priority: TaskPriority;
  due_date: string | null;
  category_id: number | null;
  category: Category | null;
  created_at: string;
  updated_at: string;
}

export interface TaskCreatePayload {
  title: string;
  description?: string | null;
  priority: TaskPriority;
  due_date?: string | null;
  category_id?: number | null;
}

export type CompletionFilter = "all" | "pending" | "completed";
