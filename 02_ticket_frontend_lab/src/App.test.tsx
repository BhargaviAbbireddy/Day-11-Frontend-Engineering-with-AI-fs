import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "./App";

const USERS_PAGE = {
  items: [
    {
      id: 1,
      name: "Alice Sample",
      email: "alice.employee@example.com",
      role: "employee",
      created_at: "2026-12-13T10:00:00Z",
    },
    {
      id: 3,
      name: "Carol Support",
      email: "carol.agent@example.com",
      role: "agent",
      created_at: "2026-12-13T10:00:00Z",
    },
  ],
  total: 2,
  page: 1,
  page_size: 100,
  total_pages: 1,
  has_next: false,
  has_prev: false,
};

const TICKETS_PAGE = {
  items: [
    {
      id: 1,
      title: "Synthetic: Laptop VPN client disconnects every 15 minutes",
      description: "VPN drops during calls.",
      category: "network",
      status: "open",
      priority: "high",
      reporter_id: 1,
      assignee_id: 3,
      created_at: "2026-12-13T10:00:00Z",
      updated_at: "2026-12-13T10:00:00Z",
      reporter: USERS_PAGE.items[0],
      assignee: USERS_PAGE.items[1],
    },
  ],
  total: 1,
  page: 1,
  page_size: 6,
  total_pages: 1,
  has_next: false,
  has_prev: false,
};

const TICKET_DETAIL = {
  ...TICKETS_PAGE.items[0],
  comments: [
    {
      id: 10,
      ticket_id: 1,
      author_id: 3,
      body: "Investigating VPN timeout logs.",
      created_at: "2026-12-13T10:05:00Z",
      author: USERS_PAGE.items[1],
    },
  ],
};

describe("Day 11 Support Ticket Frontend Lab (Row 112)", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders ticket queue, detail panel, comments, and handles 409 status conflict", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      const method = init?.method ?? "GET";

      if (url.includes("/users")) {
        return new Response(JSON.stringify(USERS_PAGE), { status: 200 });
      }
      if (url.endsWith("/tickets/1") && method === "GET") {
        return new Response(JSON.stringify(TICKET_DETAIL), { status: 200 });
      }
      if (url.endsWith("/tickets/1") && method === "PATCH") {
        return new Response(
          JSON.stringify({
            type: "https://api.example.com/problems/invalid-status-transition",
            title: "Invalid Status Transition",
            status: 409,
            detail: "Cannot transition ticket from 'closed' to 'resolved'.",
            instance: "/tickets/1",
          }),
          {
            status: 409,
            headers: { "Content-Type": "application/problem+json" },
          }
        );
      }
      if (url.includes("/tickets?")) {
        return new Response(JSON.stringify(TICKETS_PAGE), { status: 200 });
      }
      return new Response("Not found", { status: 404 });
    });

    const user = userEvent.setup();
    render(<App />);

    await waitFor(() => {
      expect(
        screen.getByRole("button", {
          name: /Laptop VPN client disconnects every 15 minutes/i,
        })
      ).toBeInTheDocument();
    });

    await waitFor(() => {
      expect(
        screen.getByText("Investigating VPN timeout logs.")
      ).toBeInTheDocument();
    });

    // Attempt status save and observe RFC 9457 409 error rendered cleanly
    await user.click(
      screen.getByRole("button", { name: /Save Status & Assignee/i })
    );
    await waitFor(() => {
      expect(
        screen.getByText(/Cannot transition ticket from 'closed' to 'resolved'/i)
      ).toBeInTheDocument();
    });
  });

  it("validates create ticket form client-side and supports server 422 Problem Details", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      const method = init?.method ?? "GET";
      if (url.includes("/users")) {
        return new Response(JSON.stringify(USERS_PAGE), { status: 200 });
      }
      if (url.endsWith("/tickets") && method === "POST") {
        return new Response(
          JSON.stringify({
            type: "https://api.example.com/problems/validation-error",
            title: "Validation Error",
            status: 422,
            detail: "Request validation failed.",
            instance: "/tickets",
            errors: [{ loc: ["body", "title"], msg: "String should have at least 3 characters" }],
          }),
          {
            status: 422,
            headers: { "Content-Type": "application/problem+json" },
          }
        );
      }
      return new Response(JSON.stringify({ ...TICKETS_PAGE, items: [], total: 0 }), {
        status: 200,
      });
    });

    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByRole("button", { name: /\+ New Ticket/i }));

    // Client-side validation catches empty form without calling POST /tickets
    await user.click(screen.getByRole("button", { name: /Submit Ticket/i }));
    expect(
      screen.getByText(/Title must be at least 3 characters/i)
    ).toBeInTheDocument();
    expect(
      screen.getByText(/Description must be at least 5 characters/i)
    ).toBeInTheDocument();

    // Bypass client check to verify server 422 mapping
    await user.click(
      screen.getByLabelText(/Bypass client-side check/i)
    );
    await user.click(screen.getByRole("button", { name: /Submit Ticket/i }));

    await waitFor(() => {
      expect(
        screen.getByText(/Validation Error \(HTTP 422\)/i)
      ).toBeInTheDocument();
    });
  });

  it("displays empty state when filters return 0 tickets and error state when API is down", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.includes("/users")) {
        return new Response(JSON.stringify(USERS_PAGE), { status: 200 });
      }
      return new Response(
        JSON.stringify({
          items: [],
          total: 0,
          page: 1,
          page_size: 6,
          total_pages: 0,
          has_next: false,
          has_prev: false,
        }),
        { status: 200 }
      );
    });

    const user = userEvent.setup();
    render(<App />);

    await waitFor(() => {
      expect(
        screen.getByText(/No matching support tickets/i)
      ).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /Simulate API Down/i }));
    expect(
      screen.getByText(/Support Ticket API \(port 8000\) is unreachable/i)
    ).toBeInTheDocument();
  });
});
