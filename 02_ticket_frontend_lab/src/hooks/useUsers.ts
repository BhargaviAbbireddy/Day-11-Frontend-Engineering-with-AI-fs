import { useEffect, useState } from "react";
import { listUsers } from "../api/users";
import type { UserRead } from "../types/ticket";

export function useUsers(simulateApiDown: boolean) {
  const [users, setUsers] = useState<UserRead[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (simulateApiDown) {
      setLoading(false);
      return;
    }

    const controller = new AbortController();
    setLoading(true);

    listUsers(controller.signal)
      .then((res) => {
        setUsers(res.items);
      })
      .catch((err) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setUsers([]);
      })
      .finally(() => {
        setLoading(false);
      });

    return () => controller.abort();
  }, [simulateApiDown]);

  return { users, loading };
}
