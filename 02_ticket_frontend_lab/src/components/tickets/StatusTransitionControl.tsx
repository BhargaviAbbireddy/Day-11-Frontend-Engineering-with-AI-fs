import { useEffect, useState } from "react";
import {
  ALLOWED_STATUS_TRANSITIONS,
  TICKET_STATUSES,
  type TicketStatus,
  type UserRead,
} from "../../types/ticket";

interface StatusTransitionControlProps {
  currentStatus: TicketStatus;
  currentAssigneeId: number | null;
  users: UserRead[];
  onUpdate: (updates: {
    status?: TicketStatus;
    assignee_id?: number | null;
  }) => Promise<void>;
}

export function StatusTransitionControl({
  currentStatus,
  currentAssigneeId,
  users,
  onUpdate,
}: StatusTransitionControlProps) {
  const [selectedStatus, setSelectedStatus] =
    useState<TicketStatus>(currentStatus);
  const [selectedAssignee, setSelectedAssignee] = useState<string>(
    currentAssigneeId ? String(currentAssigneeId) : ""
  );
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setSelectedStatus(currentStatus);
    setSelectedAssignee(currentAssigneeId ? String(currentAssigneeId) : "");
  }, [currentStatus, currentAssigneeId]);

  const allowedTargets = ALLOWED_STATUS_TRANSITIONS[currentStatus];

  const handleSave = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setSaving(true);
    try {
      await onUpdate({
        status: selectedStatus,
        assignee_id: selectedAssignee ? Number(selectedAssignee) : null,
      });
    } catch {
      // Error surfaced cleanly by useTicketDetail
    } finally {
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSave} className="transition-form">
      <div className="form-grid-2">
        <div className="field">
          <label htmlFor="detail-status-select">Workflow Status</label>
          <select
            id="detail-status-select"
            value={selectedStatus}
            onChange={(e) => setSelectedStatus(e.target.value as TicketStatus)}
          >
            {TICKET_STATUSES.map((st) => {
              const allowed = allowedTargets.includes(st);
              return (
                <option key={st} value={st}>
                  {st.replace("_", " ")}
                  {allowed ? "" : " (blocked by rule -> 409)"}
                </option>
              );
            })}
          </select>
          <p className="field-hint">
            Allowed from <strong>{currentStatus}</strong>:{" "}
            {allowedTargets.join(", ")}
          </p>
        </div>

        <div className="field">
          <label htmlFor="detail-assignee-select">Assignee</label>
          <select
            id="detail-assignee-select"
            value={selectedAssignee}
            onChange={(e) => setSelectedAssignee(e.target.value)}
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

      <button type="submit" className="btn btn-primary" disabled={saving}>
        {saving ? "Saving Changes..." : "Save Status & Assignee"}
      </button>
    </form>
  );
}
