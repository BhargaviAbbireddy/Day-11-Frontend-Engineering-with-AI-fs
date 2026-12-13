import { useState } from "react";
import { ApiProblemError } from "../api/client";
import type { TicketCreatePayload, TicketPriority, UserRead } from "../types/ticket";
import {
  validateCreateTicketFields,
  type TicketFieldErrors,
} from "../utils/ticketValidation";

export function useCreateTicketForm(
  users: UserRead[],
  onCreate: (payload: TicketCreatePayload) => Promise<void>
) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [category, setCategory] = useState("hardware");
  const [priority, setPriority] = useState<TicketPriority>("medium");
  const [reporterId, setReporterId] = useState<string>(users[0] ? String(users[0].id) : "1");
  const [assigneeId, setAssigneeId] = useState<string>("");
  const [bypassClientCheck, setBypassClientCheck] = useState(false);
  const [fieldErrors, setFieldErrors] = useState<TicketFieldErrors>({});
  const [serverError, setServerError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setServerError(null);
    if (!bypassClientCheck) {
      const clientErrors = validateCreateTicketFields({ title, description, category, reporterId });
      if (Object.keys(clientErrors).length > 0) {
        setFieldErrors(clientErrors);
        return;
      }
    }
    setFieldErrors({});
    setSubmitting(true);
    try {
      await onCreate({
        title: title.trim(),
        description: description.trim(),
        category: category.trim(),
        priority,
        reporter_id: Number(reporterId) || 1,
        assignee_id: assigneeId ? Number(assigneeId) : null,
      });
    } catch (err) {
      if (err instanceof ApiProblemError) {
        setServerError(`${err.title} (HTTP ${err.status}): ${err.detail}`);
        setFieldErrors(err.fieldErrors as TicketFieldErrors);
      } else {
        setServerError(err instanceof Error ? err.message : "Failed to create ticket.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  return {
    title, setTitle,
    description, setDescription,
    category, setCategory,
    priority, setPriority,
    reporterId, setReporterId,
    assigneeId, setAssigneeId,
    bypassClientCheck, setBypassClientCheck,
    fieldErrors, serverError, submitting,
    handleSubmit,
  };
}
