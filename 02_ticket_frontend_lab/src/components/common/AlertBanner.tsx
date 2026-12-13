interface AlertBannerProps {
  variant?: "error" | "success" | "info";
  title?: string;
  message: string;
  actionLabel?: string;
  onAction?: () => void;
}

export function AlertBanner({
  variant = "error",
  title,
  message,
  actionLabel,
  onAction,
}: AlertBannerProps) {
  const isError = variant === "error";
  return (
    <div
      className={`alert-banner alert-${variant}`}
      role={isError ? "alert" : "status"}
      aria-live={isError ? "assertive" : "polite"}
    >
      <div>
        {title && <p className="alert-title">{title}</p>}
        <p className="alert-body">{message}</p>
      </div>
      {actionLabel && onAction && (
        <button type="button" className="btn btn-secondary" onClick={onAction}>
          {actionLabel}
        </button>
      )}
    </div>
  );
}
