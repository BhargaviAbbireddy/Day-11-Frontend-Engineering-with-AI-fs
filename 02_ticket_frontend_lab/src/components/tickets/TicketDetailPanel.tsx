import type {
  CommentCreatePayload,
  TicketDetailRead,
  TicketPatchPayload,
  UserRead,
} from "../../types/ticket";
import { AlertBanner } from "../common/AlertBanner";
import { LoadingSkeleton } from "../common/LoadingSkeleton";
import { PriorityBadge } from "../common/PriorityBadge";
import { StatusBadge } from "../common/StatusBadge";
import { CommentForm } from "./CommentForm";
import { CommentList } from "./CommentList";
import { StatusTransitionControl } from "./StatusTransitionControl";

interface TicketDetailPanelProps {
  detail: TicketDetailRead | null;
  loading: boolean;
  errorMessage: string | null;
  mutationError: string | null;
  users: UserRead[];
  onRetry: () => void;
  onUpdateTicket: (payload: TicketPatchPayload) => Promise<void>;
  onPostComment: (payload: CommentCreatePayload) => Promise<void>;
}

export function TicketDetailPanel({
  detail,
  loading,
  errorMessage,
  mutationError,
  users,
  onRetry,
  onUpdateTicket,
  onPostComment,
}: TicketDetailPanelProps) {
  if (loading && !detail) {
    return (
      <aside className="panel" aria-label="Ticket detail">
        <LoadingSkeleton label="Loading ticket detail & comments..." rows={4} />
      </aside>
    );
  }

  if (errorMessage) {
    return (
      <aside className="panel" aria-label="Ticket detail">
        <AlertBanner
          variant="error"
          title="Could not load ticket details"
          message={errorMessage}
          actionLabel="Retry"
          onAction={onRetry}
        />
      </aside>
    );
  }

  if (!detail) {
    return (
      <aside className="panel detail-placeholder" aria-label="Ticket detail">
        <h2>Ticket Detail</h2>
        <p className="muted">
          Select any ticket from the queue to inspect description, change
          status, and post comments.
        </p>
      </aside>
    );
  }

  return (
    <aside className="panel" aria-labelledby="detail-heading">
      <div className="detail-top">
        <span className="ticket-id">Ticket #{detail.id}</span>
        <div className="badge-row">
          <StatusBadge status={detail.status} />
          <PriorityBadge priority={detail.priority} />
          <span className="badge badge-category">{detail.category}</span>
        </div>
      </div>

      <h2 id="detail-heading" className="detail-title">
        {detail.title}
      </h2>
      <p className="detail-desc">{detail.description}</p>

      <dl className="detail-meta-grid">
        <div>
          <dt>Reporter</dt>
          <dd>{detail.reporter?.name ?? `User #${detail.reporter_id}`}</dd>
        </div>
        <div>
          <dt>Assignee</dt>
          <dd>{detail.assignee?.name ?? "Unassigned"}</dd>
        </div>
        <div>
          <dt>Created</dt>
          <dd>{new Date(detail.created_at).toLocaleString()}</dd>
        </div>
        <div>
          <dt>Updated</dt>
          <dd>{new Date(detail.updated_at).toLocaleString()}</dd>
        </div>
      </dl>

      {mutationError && (
        <AlertBanner
          variant="error"
          title="Update Rejected by API"
          message={mutationError}
        />
      )}

      <section className="detail-section" aria-labelledby="status-ctrl-heading">
        <h3 id="status-ctrl-heading">Status &amp; Assignment</h3>
        <StatusTransitionControl
          currentStatus={detail.status}
          currentAssigneeId={detail.assignee_id}
          users={users}
          onUpdate={onUpdateTicket}
        />
      </section>

      <section className="detail-section" aria-labelledby="comments-heading">
        <h3 id="comments-heading">
          Comments ({detail.comments.length})
        </h3>
        <CommentList comments={detail.comments} />
        <CommentForm users={users} onSubmitComment={onPostComment} />
      </section>
    </aside>
  );
}
