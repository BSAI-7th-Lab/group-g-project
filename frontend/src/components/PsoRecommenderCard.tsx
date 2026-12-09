import React from "react";
import { Sparkles } from "lucide-react";
import type {
  PsoCandidateRecommendation,
  PsoOptimizationResult,
} from "../pso/slotOptimizer";
import { StatusBadge } from "./StatusBadge";

interface PsoRecommenderCardProps {
  result: PsoOptimizationResult | null;
  selectedRoomId: number | null;
  selectedStartTime: string;
  onSelectRecommendation: (candidate: PsoCandidateRecommendation) => void;
}

export const PsoRecommenderCard: React.FC<PsoRecommenderCardProps> = ({
  result,
  selectedRoomId,
  selectedStartTime,
  onSelectRecommendation,
}) => {
  if (!result) return null;

  return (
    <div className="card" style={{ borderColor: "#bfdbfe", background: "#f8fbff" }}>
      <div className="card-header">
        <div className="flex-row">
          <Sparkles size={18} color="#1d4ed8" />
          <h3 className="card-title">
            PSO Smart Classroom & Slot Recommendations
          </h3>
        </div>
        <span className="muted">
          Swarm: {result.swarmSize} particles · {result.iterations} iterations ·{" "}
          {result.feasibleCount} feasible options
        </span>
      </div>

      <p className="muted" style={{ marginTop: 0 }}>
        Fitness minimizes scheduling conflicts, capacity mismatch (preferred
        fit for batch size), room load imbalance, and floor/slot distance.
        Final booking constraints are always enforced by the backend API.
      </p>

      {result.recommendations.length === 0 ? (
        <p className="muted">No classrooms or slots available to optimize.</p>
      ) : (
        <div className="grid-2">
          {result.recommendations.slice(0, 4).map((rec, index) => {
            const isSelected =
              selectedRoomId === rec.classroom.id &&
              selectedStartTime === rec.slot.start_time;

            return (
              <div
                key={`${rec.classroom.id}-${rec.slot.start_time}`}
                className="card"
                style={{
                  marginTop: 0,
                  padding: "0.9rem",
                  borderColor: isSelected ? "#1d4ed8" : undefined,
                }}
              >
                <div className="card-header" style={{ marginBottom: "0.5rem" }}>
                  <strong>
                    #{index + 1} · {rec.classroom.name} ({rec.floor.name})
                  </strong>
                  <StatusBadge
                    variant={rec.isFeasible ? "success" : "danger"}
                    label={
                      rec.isFeasible
                        ? `Cost ${rec.breakdown.totalCost}`
                        : "Has Conflict"
                    }
                  />
                </div>
                <div className="muted" style={{ marginBottom: "0.45rem" }}>
                  Time:{" "}
                  <strong>
                    {rec.slot.start_time.slice(0, 5)} –{" "}
                    {rec.slot.end_time.slice(0, 5)}
                  </strong>{" "}
                  · Capacity: {rec.classroom.capacity} ({rec.classroom.room_type})
                </div>
                <div className="muted" style={{ fontSize: "0.78rem" }}>
                  Conflict penalty: {rec.breakdown.conflictPenalty} · Capacity
                  fit: {rec.breakdown.capacityFitPenalty} · Load balance:{" "}
                  {rec.breakdown.utilizationPenalty}
                </div>
                {!rec.isFeasible && rec.conflictReasons.length > 0 && (
                  <div
                    style={{
                      color: "#b91c1c",
                      fontSize: "0.8rem",
                      marginTop: "0.35rem",
                    }}
                  >
                    {rec.conflictReasons.join(" ")}
                  </div>
                )}
                <div style={{ marginTop: "0.65rem" }}>
                  <button
                    type="button"
                    className={`btn btn-sm ${isSelected ? "btn-primary" : "btn-secondary"}`}
                    disabled={!rec.isFeasible}
                    onClick={() => onSelectRecommendation(rec)}
                  >
                    {isSelected
                      ? "Selected for Booking"
                      : rec.isFeasible
                        ? "Use Recommendation"
                        : "Unavailable"}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
