import React, { useEffect, useState } from "react";
import { Eye, XCircle } from "lucide-react";
import { bookingsApi } from "../../api/bookings";
import { toErrorMessage } from "../../api/client";
import { AlertBanner } from "../../components/AlertBanner";
import { StatusBadge } from "../../components/StatusBadge";
import type { BookingStatus, MakeupBooking } from "../../types/api";

export const AdminBookingsPage: React.FC = () => {
  const [bookings, setBookings] = useState<MakeupBooking[]>([]);
  const [selectedBooking, setSelectedBooking] = useState<MakeupBooking | null>(null);
  const [filterDate, setFilterDate] = useState("");
  const [filterStatus, setFilterStatus] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadBookings = async (dateVal = filterDate, statusVal = filterStatus) => {
    setLoading(true);
    setError(null);
    try {
      const data = await bookingsApi.list({
        booking_date: dateVal || undefined,
        status: (statusVal || undefined) as BookingStatus | undefined,
      });
      setBookings(data);
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadBookings("", "");
  }, []);

  const handleInspect = async (id: number) => {
    setError(null);
    try {
      const detail = await bookingsApi.get(id);
      setSelectedBooking(detail);
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  const handleCancel = async (id: number) => {
    setError(null);
    setSuccess(null);
    try {
      const updated = await bookingsApi.cancel(id, {
        cancellation_reason: "Cancelled by administrator",
      });
      setSuccess(`Booking #${id} cancelled.`);
      if (selectedBooking?.id === id) {
        setSelectedBooking(updated);
      }
      await loadBookings();
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  return (
    <div>
      {error && (
        <AlertBanner
          variant="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}
      {success && (
        <AlertBanner
          variant="success"
          message={success}
          onDismiss={() => setSuccess(null)}
        />
      )}

      <div className="card">
        <div className="card-header">
          <div>
            <h1 className="card-title" style={{ fontSize: "1.2rem" }}>
              All Makeup Bookings ({bookings.length})
            </h1>
            <p className="muted" style={{ margin: 0 }}>
              Inspect scheduled & cancelled makeup sessions across all rooms and batches.
            </p>
          </div>
          <div className="flex-row">
            <input
              type="date"
              aria-label="Filter booking date"
              style={{ width: "auto" }}
              value={filterDate}
              onChange={(e) => {
                setFilterDate(e.target.value);
                void loadBookings(e.target.value, filterStatus);
              }}
            />
            <select
              aria-label="Filter booking status"
              style={{ width: "auto" }}
              value={filterStatus}
              onChange={(e) => {
                setFilterStatus(e.target.value);
                void loadBookings(filterDate, e.target.value);
              }}
            >
              <option value="">All Statuses</option>
              <option value="SCHEDULED">SCHEDULED</option>
              <option value="CANCELLED">CANCELLED</option>
            </select>
          </div>
        </div>

        {loading ? (
          <p className="muted">Loading makeup bookings...</p>
        ) : bookings.length === 0 ? (
          <p className="muted">No makeup bookings found for the current filters.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Date & Time</th>
                  <th>Classroom</th>
                  <th>Teacher</th>
                  <th>Course & Batch</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {bookings.map((bk) => (
                  <tr key={bk.id}>
                    <td>#{bk.id}</td>
                    <td>
                      {bk.booking_date}
                      <div className="muted">
                        {bk.start_time.slice(0, 5)} – {bk.end_time.slice(0, 5)}
                      </div>
                    </td>
                    <td>
                      {bk.room
                        ? `${bk.room.name} (#${bk.room.room_number})`
                        : `Room #${bk.room_id}`}
                    </td>
                    <td>
                      {bk.teacher
                        ? bk.teacher.full_name
                        : `Teacher #${bk.teacher_id}`}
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
                    <td>
                      <div className="flex-row">
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => void handleInspect(bk.id)}
                        >
                          <Eye size={13} /> Details
                        </button>
                        {bk.status === "SCHEDULED" && (
                          <button
                            type="button"
                            className="btn btn-danger btn-sm"
                            onClick={() => void handleCancel(bk.id)}
                          >
                            <XCircle size={13} /> Cancel
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {selectedBooking && (
        <div
          className="modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-label="Booking details"
        >
          <div className="modal-card">
            <div className="card-header">
              <h2 className="card-title">Makeup Booking #{selectedBooking.id}</h2>
              <StatusBadge
                variant={
                  selectedBooking.status === "SCHEDULED" ? "success" : "danger"
                }
                label={selectedBooking.status}
              />
            </div>
            <div style={{ display: "grid", gap: "0.45rem", fontSize: "0.92rem" }}>
              <div>
                <strong>Date & Time:</strong> {selectedBooking.booking_date} (
                {selectedBooking.start_time.slice(0, 5)} –{" "}
                {selectedBooking.end_time.slice(0, 5)})
              </div>
              <div>
                <strong>Classroom:</strong>{" "}
                {selectedBooking.room
                  ? `${selectedBooking.room.name} (#${selectedBooking.room.room_number}, capacity ${selectedBooking.room.capacity})`
                  : `Room #${selectedBooking.room_id}`}
              </div>
              <div>
                <strong>Teacher:</strong>{" "}
                {selectedBooking.teacher
                  ? `${selectedBooking.teacher.full_name} (${selectedBooking.teacher.employee_code})`
                  : `Teacher #${selectedBooking.teacher_id}`}
              </div>
              <div>
                <strong>Course:</strong>{" "}
                {selectedBooking.course
                  ? `${selectedBooking.course.code} – ${selectedBooking.course.title}`
                  : `Course #${selectedBooking.course_id}`}
              </div>
              <div>
                <strong>Student Batch:</strong>{" "}
                {selectedBooking.batch
                  ? `${selectedBooking.batch.batch_code} (${selectedBooking.batch.program_name}, Sem ${selectedBooking.batch.semester}, ${selectedBooking.batch.student_count} students)`
                  : `Batch #${selectedBooking.batch_id}`}
              </div>
              <div>
                <strong>Compensating Regular Slot:</strong>{" "}
                {selectedBooking.regular_timetable
                  ? `#${selectedBooking.regular_timetable.id} (${selectedBooking.regular_timetable.day_of_week} ${selectedBooking.regular_timetable.start_time.slice(0, 5)}–${selectedBooking.regular_timetable.end_time.slice(0, 5)})`
                  : "Standalone makeup session"}
              </div>
              <div>
                <strong>Reason:</strong> {selectedBooking.reason || "—"}
              </div>
              {selectedBooking.cancellation_reason && (
                <div>
                  <strong>Cancellation Reason:</strong>{" "}
                  {selectedBooking.cancellation_reason}
                </div>
              )}
            </div>
            <div style={{ marginTop: "1rem", textAlign: "right" }}>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setSelectedBooking(null)}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
