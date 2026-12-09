import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Database, RefreshCw } from "lucide-react";
import { academicApi } from "../../api/academic";
import { bookingsApi } from "../../api/bookings";
import { toErrorMessage } from "../../api/client";
import { roomsApi } from "../../api/rooms";
import { timetablesApi } from "../../api/timetables";
import { AlertBanner } from "../../components/AlertBanner";
import { StatusBadge } from "../../components/StatusBadge";
import type { MakeupBooking } from "../../types/api";

export const AdminDashboard: React.FC = () => {
  const [counts, setCounts] = useState({
    floors: 0,
    classrooms: 0,
    activeClassrooms: 0,
    teachers: 0,
    courses: 0,
    batches: 0,
    timetables: 0,
    scheduledBookings: 0,
    cancelledBookings: 0,
  });
  const [recentBookings, setRecentBookings] = useState<MakeupBooking[]>([]);
  const [loading, setLoading] = useState(true);
  const [seeding, setSeeding] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);

  const loadSummary = async () => {
    setLoading(true);
    setError(null);
    try {
      const [floors, classrooms, teachers, courses, batches, timetables, bookings] =
        await Promise.all([
          roomsApi.listFloors(),
          roomsApi.listClassrooms(),
          academicApi.listTeachers(),
          academicApi.listCourses(),
          academicApi.listBatches(),
          timetablesApi.list(),
          bookingsApi.list(),
        ]);

      setCounts({
        floors: floors.length,
        classrooms: classrooms.length,
        activeClassrooms: classrooms.filter((c) => c.is_active).length,
        teachers: teachers.length,
        courses: courses.length,
        batches: batches.length,
        timetables: timetables.length,
        scheduledBookings: bookings.filter((b) => b.status === "SCHEDULED").length,
        cancelledBookings: bookings.filter((b) => b.status === "CANCELLED").length,
      });
      setRecentBookings(bookings.slice(0, 6));
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadSummary();
  }, []);

  const handleSeed = async () => {
    setSeeding(true);
    setError(null);
    setInfo(null);
    try {
      const res = await timetablesApi.seedUniversityData();
      setInfo(
        `Seeded ${res.floors_created ?? 0} floors, ${res.classrooms_created ?? 0} classrooms, ` +
          `${res.teachers_created ?? 0} teachers, ${res.courses_created ?? 0} courses, ` +
          `${res.batches_created ?? 0} batches, ${res.timetables_created ?? 0} timetable entries.`,
      );
      await loadSummary();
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
            <h1 className="card-title" style={{ fontSize: "1.25rem" }}>
              Admin Dashboard
            </h1>
            <p className="muted" style={{ margin: 0 }}>
              Real-time overview of floors, rooms, timetables, and makeup class bookings.
            </p>
          </div>
          <div className="flex-row">
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              disabled={loading}
              onClick={() => void loadSummary()}
            >
              <RefreshCw size={15} /> Refresh
            </button>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              disabled={seeding}
              onClick={() => void handleSeed()}
            >
              <Database size={15} /> {seeding ? "Seeding..." : "Seed Sample Data"}
            </button>
          </div>
        </div>

        {error && <AlertBanner variant="error" message={error} />}
        {info && (
          <AlertBanner
            variant="success"
            message={info}
            onDismiss={() => setInfo(null)}
          />
        )}

        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-label">Floors</div>
            <div className="stat-value">{counts.floors}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Classrooms (Active)</div>
            <div className="stat-value">
              {counts.classrooms}{" "}
              <span className="muted">({counts.activeClassrooms})</span>
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Teachers / Courses</div>
            <div className="stat-value">
              {counts.teachers} / {counts.courses}
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Student Batches</div>
            <div className="stat-value">{counts.batches}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Regular Timetable Slots</div>
            <div className="stat-value">{counts.timetables}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Scheduled / Cancelled</div>
            <div className="stat-value">
              {counts.scheduledBookings} / {counts.cancelledBookings}
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h2 className="card-title">Recent Makeup Bookings</h2>
          <Link to="/admin/bookings" className="btn btn-secondary btn-sm">
            Manage All Bookings
          </Link>
        </div>

        {loading ? (
          <p className="muted">Loading bookings...</p>
        ) : recentBookings.length === 0 ? (
          <p className="muted">No makeup bookings recorded yet.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Date & Time</th>
                  <th>Room</th>
                  <th>Teacher</th>
                  <th>Course & Batch</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {recentBookings.map((bk) => (
                  <tr key={bk.id}>
                    <td>#{bk.id}</td>
                    <td>
                      {bk.booking_date}
                      <div className="muted">
                        {bk.start_time.slice(0, 5)} – {bk.end_time.slice(0, 5)}
                      </div>
                    </td>
                    <td>{bk.room ? bk.room.name : `Room #${bk.room_id}`}</td>
                    <td>
                      {bk.teacher ? bk.teacher.full_name : `Teacher #${bk.teacher_id}`}
                    </td>
                    <td>
                      {bk.course ? bk.course.code : `Course #${bk.course_id}`} ·{" "}
                      {bk.batch ? bk.batch.batch_code : `Batch #${bk.batch_id}`}
                    </td>
                    <td>
                      <StatusBadge
                        variant={bk.status === "SCHEDULED" ? "success" : "danger"}
                        label={bk.status}
                      />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
