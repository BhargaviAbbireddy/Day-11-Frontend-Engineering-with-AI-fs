import { memo } from "react";
import type { TicketRead } from "../../types/ticket";
import { PriorityBadge } from "../common/PriorityBadge";
import { StatusBadge } from "../common/StatusBadge";

interface TicketCardProps {
  ticket: TicketRead;
  isSelected: boolean;
  onSelect: (ticketId: number) => void;
}

export const TicketCard = memo(function TicketCard({
  ticket,
  isSelected,
  onSelect,
}: TicketCardProps) {
  return (
    <article
      className={`ticket-card ${isSelected ? "ticket-card-selected" : ""}`}
    >
      <div className="ticket-card-top">
        <span className="ticket-id">#{ticket.id}</span>
        <div className="badge-row">
          <StatusBadge status={ticket.status} />
          <PriorityBadge priority={ticket.priority} />
          <span className="badge badge-category">{ticket.category}</span>
        </div>
      </div>

      <h3 className="ticket-card-title">
        <button
          type="button"
          className="ticket-select-btn"
          aria-pressed={isSelected}
          onClick={() => onSelect(ticket.id)}
        >
          {ticket.title}
        </button>
      </h3>

      <p className="ticket-card-excerpt">{ticket.description}</p>

      <div className="ticket-card-footer">
        <span>
          Reporter: <strong>{ticket.reporter?.name ?? `#${ticket.reporter_id}`}</strong>
        </span>
        <span>
          Assignee:{" "}
          <strong>{ticket.assignee?.name ?? "Unassigned"}</strong>
        </span>
      </div>
    </article>
  );
});
