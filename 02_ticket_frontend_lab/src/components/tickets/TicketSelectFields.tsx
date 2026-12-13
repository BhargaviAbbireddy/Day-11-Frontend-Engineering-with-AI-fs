import {
  TICKET_CATEGORIES,
  TICKET_PRIORITIES,
  type TicketPriority,
  type UserRead,
} from "../../types/ticket";
import type { TicketFieldErrors } from "../../utils/ticketValidation";

interface TicketSelectFieldsProps {
  category: string;
  priority: TicketPriority;
  reporterId: string;
  assigneeId: string;
  users: UserRead[];
  fieldErrors: TicketFieldErrors;
  onCategoryChange: (value: string) => void;
  onPriorityChange: (value: TicketPriority) => void;
  onReporterChange: (value: string) => void;
  onAssigneeChange: (value: string) => void;
}

export function TicketSelectFields({
  category,
  priority,
  reporterId,
  assigneeId,
  users,
  fieldErrors,
  onCategoryChange,
  onPriorityChange,
  onReporterChange,
  onAssigneeChange,
}: TicketSelectFieldsProps) {
  return (
    <>
      <div className="form-grid-2">
        <div className="field">
          <label htmlFor="create-category">Category *</label>
          <select
            id="create-category"
            value={category}
            onChange={(e) => onCategoryChange(e.target.value)}
            aria-invalid={Boolean(fieldErrors.category)}
          >
            {TICKET_CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
          {fieldErrors.category && (
            <p className="field-error" role="alert">
              {fieldErrors.category}
            </p>
          )}
        </div>

        <div className="field">
          <label htmlFor="create-priority">Priority *</label>
          <select
            id="create-priority"
            value={priority}
            onChange={(e) => onPriorityChange(e.target.value as TicketPriority)}
          >
            {TICKET_PRIORITIES.map((pr) => (
              <option key={pr} value={pr}>
                {pr}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="form-grid-2">
        <div className="field">
          <label htmlFor="create-reporter">Reporter *</label>
          <select
            id="create-reporter"
            value={reporterId}
            onChange={(e) => onReporterChange(e.target.value)}
            aria-invalid={Boolean(fieldErrors.reporter_id)}
          >
            {users.length === 0 && <option value="1">Default User #1</option>}
            {users.map((u) => (
              <option key={u.id} value={u.id}>
                {u.name} ({u.role})
              </option>
            ))}
          </select>
          {fieldErrors.reporter_id && (
            <p className="field-error" role="alert">
              {fieldErrors.reporter_id}
            </p>
          )}
        </div>

        <div className="field">
          <label htmlFor="create-assignee">Assignee (Optional)</label>
          <select
            id="create-assignee"
            value={assigneeId}
            onChange={(e) => onAssigneeChange(e.target.value)}
          >
            <option value="">Unassigned</option>
            {users.map((u) => (
              <option key={u.id} value={u.id}>
                {u.name} ({u.role})
              </option>
            ))}
          </select>
        </div>
      </div>
    </>
  );
}
