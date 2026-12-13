interface LoadingSkeletonProps {
  label?: string;
  rows?: number;
}

export function LoadingSkeleton({
  label = "Loading tickets from API...",
  rows = 3,
}: LoadingSkeletonProps) {
  return (
    <div className="loading-box" role="status" aria-live="polite">
      <p className="loading-label">{label}</p>
      <div className="skeleton-stack" aria-hidden="true">
        {Array.from({ length: rows }).map((_, index) => (
          <div key={`skeleton-${index}`} className="skeleton-row" />
        ))}
      </div>
    </div>
  );
}
