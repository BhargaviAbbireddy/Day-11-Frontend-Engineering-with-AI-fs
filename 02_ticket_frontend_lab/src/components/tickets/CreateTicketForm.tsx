import { useCreateTicketForm } from "../../hooks/useCreateTicketForm";
import type { TicketCreatePayload, UserRead } from "../../types/ticket";
import { AlertBanner } from "../common/AlertBanner";
import { TicketSelectFields } from "./TicketSelectFields";

interface CreateTicketFormProps {
  users: UserRead[];
  disabled: boolean;
  onCreate: (payload: TicketCreatePayload) => Promise<void>;
  onCancel: () => void;
}

export function CreateTicketForm({
  users,
  disabled,
  onCreate,
  onCancel,
}: CreateTicketFormProps) {
  const form = useCreateTicketForm(users, onCreate);

  return (
    <section className="panel" aria-labelledby="create-ticket-heading">
      <div className="panel-header">
        <div>
          <h2 id="create-ticket-heading">Create Support Ticket</h2>
          <p className="muted">
            Validates client-side for immediate UX and maps FastAPI 422 Problem Details server errors.
          </p>
        </div>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Back to Queue
        </button>
      </div>
      {form.serverError && (
        <AlertBanner
          variant="error"
          title="Server Validation / API Error"
          message={form.serverError}
        />
      )}
      <form onSubmit={form.handleSubmit} className="stacked-form" noValidate>
        <div className="field">
          <label htmlFor="create-title">Ticket Title *</label>
          <input
            id="create-title"
            type="text"
            value={form.title}
            onChange={(e) => form.setTitle(e.target.value)}
            placeholder="e.g., Floor 3 Wi-Fi drops during standup"
            aria-invalid={Boolean(form.fieldErrors.title)}
            aria-describedby={form.fieldErrors.title ? "create-title-err" : undefined}
          />
          {form.fieldErrors.title && (
            <p id="create-title-err" className="field-error" role="alert">
              {form.fieldErrors.title}
            </p>
          )}
        </div>
        <TicketSelectFields
          category={form.category}
          priority={form.priority}
          reporterId={form.reporterId}
          assigneeId={form.assigneeId}
          users={users}
          fieldErrors={form.fieldErrors}
          onCategoryChange={form.setCategory}
          onPriorityChange={form.setPriority}
          onReporterChange={form.setReporterId}
          onAssigneeChange={form.setAssigneeId}
        />
        <div className="field">
          <label htmlFor="create-description">Description *</label>
          <textarea
            id="create-description"
            rows={4}
            value={form.description}
            onChange={(e) => form.setDescription(e.target.value)}
            placeholder="Describe symptoms, steps to reproduce, and impact (min 5 chars)..."
            aria-invalid={Boolean(form.fieldErrors.description)}
            aria-describedby={form.fieldErrors.description ? "create-desc-err" : undefined}
          />
          {form.fieldErrors.description && (
            <p id="create-desc-err" className="field-error" role="alert">
              {form.fieldErrors.description}
            </p>
          )}
        </div>
        <label htmlFor="bypass-client-validation" className="checkbox-row">
          <input
            id="bypass-client-validation"
            type="checkbox"
            checked={form.bypassClientCheck}
            onChange={(e) => form.setBypassClientCheck(e.target.checked)}
          />
          <span>Bypass client-side check to verify FastAPI server 422 validation</span>
        </label>
        <div className="button-group">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={disabled || form.submitting}
          >
            {form.submitting ? "Submitting..." : "Submit Ticket"}
          </button>
          <button type="button" className="btn btn-ghost" onClick={onCancel}>
            Cancel
          </button>
        </div>
      </form>
    </section>
  );
}
