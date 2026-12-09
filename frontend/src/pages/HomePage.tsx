import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Database, GraduationCap, ShieldCheck } from "lucide-react";
import { systemApi } from "../api/system";
import { timetablesApi } from "../api/timetables";
import { toErrorMessage } from "../api/client";
import { getApiBaseUrl } from "../config/env";
import type { HealthStatus } from "../types/api";
import { AlertBanner } from "../components/AlertBanner";
import { StatusBadge } from "../components/StatusBadge";

export const HomePage: React.FC = () => {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [seedMsg, setSeedMsg] = useState<string | null>(null);
  const [seeding, setSeeding] = useState(false);

  const loadHealth = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await systemApi.getHealth();
      setHealth(data);
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadHealth();
  }, []);

  const handleSeed = async () => {
    setSeeding(true);
    setSeedMsg(null);
    setError(null);
    try {
      const res = await timetablesApi.seedUniversityData();
      setSeedMsg(
        `Seeded: ${res.floors_created ?? 0} floors, ${res.classrooms_created ?? 0} classrooms, ` +
          `${res.teachers_created ?? 0} teachers, ${res.courses_created ?? 0} courses, ` +
          `${res.batches_created ?? 0} batches, ${res.timetables_created ?? 0} timetable entries.`,
      );
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setSeeding(false);
    }
  };

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <div>
            <h1 style={{ margin: "0 0 0.25rem 0", fontSize: "1.45rem" }}>
              University Makeup Class Finder
            </h1>
            <p className="muted" style={{ margin: 0 }}>
              Connected to FastAPI backend at <code>{getApiBaseUrl()}</code>
            </p>
          </div>
          <div className="flex-row">
            {loading ? (
              <StatusBadge variant="info" label="Checking Backend..." />
            ) : health ? (
              <StatusBadge
                variant={health.database === "connected" ? "success" : "warning"}
                label={`API ${health.status} · DB ${health.database}`}
              />
            ) : (
              <StatusBadge variant="danger" label="Backend Offline" />
            )}
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => void loadHealth()}
            >
              Refresh Status
            </button>
          </div>
        </div>

        {error && <AlertBanner variant="error" message={error} />}
        {seedMsg && (
          <AlertBanner
            variant="success"
            title="Database Seed Complete"
            message={seedMsg}
            onDismiss={() => setSeedMsg(null)}
          />
        )}

        <div className="grid-2">
          <div className="card" style={{ marginTop: 0 }}>
            <div className="flex-row" style={{ marginBottom: "0.5rem" }}>
              <ShieldCheck size={20} color="#1d4ed8" />
              <h2 className="card-title">Admin Portal (Anum)</h2>
            </div>
            <p className="muted">
              Manage university floors, classrooms, availability schedules,
              regular timetables, academic directory, and monitor all makeup
              bookings.
            </p>
            <Link to="/admin" className="btn btn-primary">
              Open Admin Portal
            </Link>
          </div>

          <div className="card" style={{ marginTop: 0 }}>
            <div className="flex-row" style={{ marginBottom: "0.5rem" }}>
              <GraduationCap size={20} color="#1d4ed8" />
              <h2 className="card-title">Teacher Portal (Yusra)</h2>
            </div>
            <p className="muted">
              Sign in as a faculty member, check classroom & slot availability
              by date, get PSO-optimized recommendations, and book or cancel
              makeup classes.
            </p>
            <Link to="/teacher" className="btn btn-primary">
              Open Teacher Portal
            </Link>
          </div>
        </div>

        <div
          style={{
            marginTop: "1rem",
            paddingTop: "1rem",
            borderTop: "1px solid var(--border)",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            flexWrap: "wrap",
            gap: "0.75rem",
          }}
        >
          <span className="muted">
            First time running? Seed 3 floors, 12 classrooms, sample teachers,
            courses, BS AI/CS 5th & 7th batches, and regular timetables.
          </span>
          <button
            type="button"
            className="btn btn-secondary"
            disabled={seeding}
            onClick={() => void handleSeed()}
          >
            <Database size={16} />
            {seeding ? "Seeding..." : "Seed Sample University Data"}
          </button>
        </div>
      </div>
    </div>
  );
};
