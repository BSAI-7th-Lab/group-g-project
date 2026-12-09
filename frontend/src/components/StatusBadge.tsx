import React from "react";

interface StatusBadgeProps {
  variant: "success" | "danger" | "warning" | "info";
  label: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ variant, label }) => {
  return <span className={`badge badge-${variant}`}>{label}</span>;
};
