import React from "react";

interface AlertBannerProps {
  variant: "error" | "success" | "warning" | "info";
  title?: string;
  message: string;
  details?: string[];
  onDismiss?: () => void;
}

export const AlertBanner: React.FC<AlertBannerProps> = ({
  variant,
  title,
  message,
  details,
  onDismiss,
}) => {
  return (
    <div className={`alert alert-${variant}`} role="alert">
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "flex-start",
          gap: "0.75rem",
        }}
      >
        <div>
          {title && <strong style={{ display: "block", marginBottom: 2 }}>{title}</strong>}
          <span>{message}</span>
          {details && details.length > 0 && (
            <ul style={{ margin: "0.4rem 0 0 1.2rem", padding: 0 }}>
              {details.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          )}
        </div>
        {onDismiss && (
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={onDismiss}
          >
            Dismiss
          </button>
        )}
      </div>
    </div>
  );
};
