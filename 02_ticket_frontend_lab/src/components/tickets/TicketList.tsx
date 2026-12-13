import type { TicketRead } from "../../types/ticket";
import { EmptyState } from "../common/EmptyState";
import { TicketCard } from "./TicketCard";

interface TicketListProps {
  tickets: TicketRead[];
  selectedTicketId: number | null;
  onSelectTicket: (ticketId: number) => void;
  onResetFilters: () => void;
}

export function TicketList({
  tickets,
  selectedTicketId,
  onSelectTicket,
  onResetFilters,
}: TicketListProps) {
  if (tickets.length === 0) {
    return (
      <EmptyState
        title="No matching support tickets"
        description="No tickets match your active filters, or no tickets have been created yet."
        actionLabel="Reset Filters"
        onAction={onResetFilters}
      />
    );
  }

  return (
    <ul className="ticket-list">
      {tickets.map((ticket) => (
        <li key={ticket.id}>
          <TicketCard
            ticket={ticket}
            isSelected={ticket.id === selectedTicketId}
            onSelect={onSelectTicket}
          />
        </li>
      ))}
    </ul>
  );
}
