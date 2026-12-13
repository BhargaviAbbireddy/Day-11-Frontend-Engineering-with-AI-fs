import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "./App";

const SAMPLE_TASKS = [
  {
    id: 1,
    title: "Configure CORSMiddleware for localhost:5173",
    description: "Allow React Vite origin",
    completed: false,
    priority: "high",
    due_date: "2026-12-20",
    category_id: 1,
    category: {
      id: 1,
      name: "Backend",
      description: "FastAPI work",
      created_at: "2026-12-13T10:00:00Z",
    },
    created_at: "2026-12-13T10:00:00Z",
    updated_at: "2026-12-13T10:00:00Z",
  },
  {
    id: 2,
    title: "Audit TaskCard contrast",
    description: null,
    completed: true,
    priority: "low",
    due_date: null,
    category_id: null,
    category: null,
    created_at: "2026-12-13T11:00:00Z",
    updated_at: "2026-12-13T11:00:00Z",
  },
];

describe("Day 11 Practice App (Rows 109-111)", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders React fundamentals counter and keyed checklist without direct DOM access", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(
      async () => new Response(JSON.stringify([]), { status: 200 })
    );

    const user = userEvent.setup();
    render(<App />);

    expect(screen.getByText(/Count:/i)).toHaveTextContent("Count: 0");
    await user.click(screen.getByRole("button", { name: /Increase/i }));
    expect(screen.getByText(/Count:/i)).toHaveTextContent("Count: 1");

    await user.type(
      screen.getByLabelText(/Add React practice item/i),
      "Use stable list keys"
    );
    await user.click(screen.getByRole("button", { name: /Add Item/i }));
    expect(screen.getByText("Use stable list keys")).toBeInTheDocument();

    // Empty API state is visible when backend returns []
    await waitFor(() => {
      expect(
        screen.getByText(/No tasks match the current view/i)
      ).toBeInTheDocument();
    });
  });

  it("loads /tasks from FastAPI in useEffect, supports filtering, and shows error state when API is down", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/tasks")) {
        return new Response(JSON.stringify(SAMPLE_TASKS), { status: 200 });
      }
      if (url.endsWith("/categories")) {
        return new Response(
          JSON.stringify([
            {
              id: 1,
              name: "Backend",
              description: "FastAPI work",
              created_at: "2026-12-13T10:00:00Z",
            },
          ]),
          { status: 200 }
        );
      }
      return new Response("Not found", { status: 404 });
    });

    const user = userEvent.setup();
    render(<App />);

    await waitFor(() => {
      expect(
        screen.getByText("Configure CORSMiddleware for localhost:5173")
      ).toBeInTheDocument();
    });
    expect(screen.getByText("Audit TaskCard contrast")).toBeInTheDocument();

    // Filter using accessible TaskFilterBar
    await user.click(screen.getByRole("button", { name: "Pending" }));
    expect(
      screen.getByText("Configure CORSMiddleware for localhost:5173")
    ).toBeInTheDocument();
    expect(
      screen.queryByText("Audit TaskCard contrast")
    ).not.toBeInTheDocument();

    // Simulate API down -> error state visible
    await user.click(
      screen.getByRole("button", { name: /Simulate API Down/i })
    );
    expect(
      screen.getByText(/Unable to load \/tasks from API/i)
    ).toBeInTheDocument();
  });

  it("displays real fetch network error when FastAPI backend is unreachable", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(
      new TypeError("Failed to fetch")
    );

    render(<App />);

    await waitFor(() => {
      expect(
        screen.getByText(/Unable to load \/tasks from API/i)
      ).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: /Retry Connection/i })).toBeInTheDocument();
  });
});
