import React, { useEffect, useState } from "react";
import { LogIn } from "lucide-react";
import { academicApi } from "../../api/academic";
import { toErrorMessage } from "../../api/client";
import { AlertBanner } from "../../components/AlertBanner";
import type { Teacher } from "../../types/api";

interface TeacherLoginPageProps {
  onLogin: (teacher: Teacher) => void;
}

export const TeacherLoginPage: React.FC<TeacherLoginPageProps> = ({
  onLogin,
}) => {
  const [teachers, setTeachers] = useState<Teacher[]>([]);
  const [identifier, setIdentifier] = useState("");
  const [selectedTeacherId, setSelectedTeacherId] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void (async () => {
      setLoading(true);
      setError(null);
      try {
        const list = await academicApi.listTeachers();
        setTeachers(list);
        if (list[0]) {
          setSelectedTeacherId(String(list[0].id));
        }
      } catch (err) {
        setError(toErrorMessage(err));
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    const query = identifier.trim().toLowerCase();
    let matched: Teacher | undefined;

    if (query) {
      matched = teachers.find(
        (t) =>
          t.employee_code.toLowerCase() === query ||
          t.email.toLowerCase() === query,
      );
      if (!matched) {
        setError(
          `No registered teacher matched "${identifier}". Select a faculty profile or check Employee Code.`,
        );
        return;
      }
    } else {
      matched = teachers.find((t) => String(t.id) === selectedTeacherId);
    }

    if (!matched) {
      setError("Please select a registered teacher to continue.");
      return;
    }

    onLogin(matched);
  };

  return (
    <div style={{ maxWidth: 520, margin: "1.5rem auto" }}>
      <div className="card">
        <h1 className="card-title" style={{ fontSize: "1.3rem", marginBottom: "0.35rem" }}>
          Teacher Portal Sign-In
        </h1>
        <p className="muted" style={{ marginTop: 0 }}>
          Sign in with your university Employee Code / Email or choose a
          registered faculty profile from the database.
        </p>

        {error && (
          <AlertBanner
            variant="error"
            message={error}
            onDismiss={() => setError(null)}
          />
        )}

        {loading ? (
          <p className="muted">Loading faculty directory...</p>
        ) : teachers.length === 0 ? (
          <AlertBanner
            variant="warning"
            title="No teachers registered yet"
            message="Use 'Seed Sample University Data' on the Overview page or register teachers in the Admin Portal first."
          />
        ) : (
          <form onSubmit={handleSubmit} style={{ display: "grid", gap: "0.9rem" }}>
            <div className="form-group">
              <label htmlFor="teacher-select">Select Faculty Profile</label>
              <select
                id="teacher-select"
                value={selectedTeacherId}
                onChange={(e) => setSelectedTeacherId(e.target.value)}
              >
                {teachers.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.full_name} ({t.employee_code} · {t.department})
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="teacher-code">
                Or Enter Employee Code / Email (optional)
              </label>
              <input
                id="teacher-code"
                type="text"
                placeholder="e.g. FAC-101 or ayesha.khan@university.edu"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
              />
            </div>

            <button type="submit" className="btn btn-primary">
              <LogIn size={16} /> Continue to Teacher Dashboard
            </button>
          </form>
        )}
      </div>
    </div>
  );
};
