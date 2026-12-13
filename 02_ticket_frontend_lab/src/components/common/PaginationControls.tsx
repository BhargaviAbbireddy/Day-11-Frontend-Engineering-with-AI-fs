interface PaginationControlsProps {
  page: number;
  totalPages: number;
  total: number;
  hasPrev: boolean;
  hasNext: boolean;
  onPageChange: (nextPage: number) => void;
}

export function PaginationControls({
  page,
  totalPages,
  total,
  hasPrev,
  hasNext,
  onPageChange,
}: PaginationControlsProps) {
  if (total === 0) return null;

  return (
    <nav className="pagination-bar" aria-label="Ticket list pagination">
      <span className="pagination-info">
        Page <strong>{page}</strong> of <strong>{totalPages}</strong> ({total}{" "}
        tickets)
      </span>
      <div className="button-group">
        <button
          type="button"
          className="btn btn-secondary"
          disabled={!hasPrev}
          onClick={() => onPageChange(page - 1)}
        >
          Previous
        </button>
        <button
          type="button"
          className="btn btn-secondary"
          disabled={!hasNext}
          onClick={() => onPageChange(page + 1)}
        >
          Next
        </button>
      </div>
    </nav>
  );
}
