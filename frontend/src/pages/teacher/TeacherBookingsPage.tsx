import React, { useState } from "react";
import { XCircle } from "lucide-react";
import { bookingsApi } from "../../api/bookings";
import { toErrorMessage } from "../../api/client";
import { AlertBanner } from "../../components/AlertBanner";
import { StatusBadge } from "../../components/StatusBadge";
import type { MakeupBooking } from "../../types/api";

interface TeacherBookingsListProps {
  bookings: MakeupBooking[];
  loading: boolean;
  onBookingCancelled: () => Promise<void> | void;
}

export const TeacherBookingsList: React.FC<TeacherBookingsListProps> = ({
  bookings,
  loading,
  onBookingCancelled,
}) => {
  const [cancellingId, setCancellingId] = useState<number | null>(null);
  const [reasonById, setReasonById] = useState<Record<number, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const today = new Date().toISOString().slice(0, 10);
  const upcoming = bookings.filter(
    (b) => b.status === "SCHEDULED" && b.booking_date >= today,
  );
  const previousOrCancelled = bookings.filter(
    (b) => b.status === "CANCELLED" || b.booking_date < today,
  );

  const handleCancel = async (bookingId: number) => {
    setCancellingId(bookingId);
    setError(null);
    setSuccess(null);
    try {
      await bookingsApi.cancel(bookingId, {
        cancellation_reason:
          reasonById[bookingId]?.trim() || "Cancelled by teacher",
      });
      setSuccess(`Booking #${bookingId} cancelled and slot released.`);
      await onBookingCancelled();
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setCancellingId(null);
    }
  };

  const renderRows = (rows: MakeupBooking[], allowCancel: boolean) => (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Date & Time</th>
            <th>Classroom</th>
            <th>Course & Batch</th>
            <th>Reason</th>
            <th>Status</th>
            {allowCancel && <th>Action</th>}
          </tr>
        </thead>
        <tbody>
          {rows.map((bk) => (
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
                {bk.course ? bk.course.code : `Course #${bk.course_id}`} ·{" "}
                {bk.batch ? bk.batch.batch_code : `Batch #${bk.batch_id}`}
              </td>
              <td>
                {bk.reason || "—"}
                {bk.cancellation_reason && (
                  <div className="muted">
                    Cancelled: {bk.cancellation_reason}
                  </div>
                )}
              </td>
              <td>
                <StatusBadge
                  variant={bk.status === "SCHEDULED" ? "success" : "danger"}
                  label={bk.status}
                />
              </td>
              {allowCancel && (
                <td>
                  {bk.status === "SCHEDULED" && (
                    <div className="flex-row">
                      <input
                        type="text"
                        placeholder="Optional reason"
                        style={{ width: 135 }}
                        value={reasonById[bk.id] ?? ""}
                        onChange={(e) =>
                          setReasonById((prev) => ({
                            ...prev,
                            [bk.id]: e.target.value,
                          }))
                        }
                      />
                      <button
                        type="button"
                        className="btn btn-danger btn-sm"
                        disabled={cancellingId === bk.id}
                        onClick={() => void handleCancel(bk.id)}
                      >
                        <XCircle size={13} />
                        {cancellingId === bk.id ? "Cancelling..." : "Cancel"}
                      </button>
                    </div>
                  )}
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );

  return (
    <div className="card">
      <h2 className="card-title" style={{ marginBottom: "0.75rem" }}>
        My Upcoming & Previous Makeup Bookings ({bookings.length})
      </h2>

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

      {loading ? (
        <p className="muted">Loading your bookings...</p>
      ) : (
        <>
          <h3 style={{ fontSize: "0.95rem", marginBottom: "0.5rem" }}>
            Upcoming Scheduled Bookings ({upcoming.length})
          </h3>
          {upcoming.length === 0 ? (
            <p className="muted">No upcoming makeup bookings scheduled.</p>
          ) : (
            renderRows(upcoming, true)
          )}

          <h3 style={{ fontSize: "0.95rem", margin: "1.1rem 0 0.5rem 0" }}>
            Previous / Cancelled Bookings ({previousOrCancelled.length})
          </h3>
          {previousOrCancelled.length === 0 ? (
            <p className="muted">No previous or cancelled bookings.</p>
          ) : (
            renderRows(previousOrCancelled, false)
          )}
        </>
      )}
    </div>
  );
};
