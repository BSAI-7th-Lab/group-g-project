import React, { useEffect, useMemo, useState } from "react";
import { CalendarCheck2, LogOut, Sparkles } from "lucide-react";
import { academicApi } from "../../api/academic";
import { bookingsApi } from "../../api/bookings";
import { ApiClientError, toErrorMessage } from "../../api/client";
import { roomsApi } from "../../api/rooms";
import { timetablesApi } from "../../api/timetables";
import { AlertBanner } from "../../components/AlertBanner";
import { PsoRecommenderCard } from "../../components/PsoRecommenderCard";
import { StatusBadge } from "../../components/StatusBadge";
import {
  runSlotOptimizationPSO,
  type PsoCandidateRecommendation,
  type PsoOptimizationResult,
} from "../../pso/slotOptimizer";
import type {
  AvailabilityResponse,
  Classroom,
  Course,
  MakeupBooking,
  RegularTimetable,
  SlotAvailability,
  StudentBatch,
  Teacher,
} from "../../types/api";
import { TeacherBookingsList } from "./TeacherBookingsPage";

interface TeacherDashboardProps {
  teacher: Teacher;
  onLogout: () => void;
}

function defaultMakeupDate(): string {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  return d.toISOString().slice(0, 10);
}

export const TeacherDashboard: React.FC<TeacherDashboardProps> = ({
  teacher,
  onLogout,
}) => {
  const [bookingDate, setBookingDate] = useState<string>(defaultMakeupDate());
  const [courses, setCourses] = useState<Course[]>([]);
  const [batches, setBatches] = useState<StudentBatch[]>([]);
  const [selectedCourseId, setSelectedCourseId] = useState<string>("");
  const [selectedBatchId, setSelectedBatchId] = useState<string>("");

  const [availability, setAvailability] = useState<AvailabilityResponse | null>(
    null,
  );
  const [timetablesForDate, setTimetablesForDate] = useState<RegularTimetable[]>(
    [],
  );
  const [activeBookingsForDate, setActiveBookingsForDate] = useState<
    MakeupBooking[]
  >([]);
  const [teacherBookings, setTeacherBookings] = useState<MakeupBooking[]>([]);

  const [selectedRoom, setSelectedRoom] = useState<Classroom | null>(null);
  const [startTime, setStartTime] = useState("10:00:00");
  const [endTime, setEndTime] = useState("11:30:00");
  const [compensatedTimetableId, setCompensatedTimetableId] = useState("");
  const [reason, setReason] = useState("");
  const [floorFilter, setFloorFilter] = useState<string>("");

  const [psoResult, setPsoResult] = useState<PsoOptimizationResult | null>(null);
  const [loadingInitial, setLoadingInitial] = useState(true);
  const [loadingDateData, setLoadingDateData] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const [error, setError] = useState<string | null>(null);
  const [errorDetails, setErrorDetails] = useState<string[]>([]);
  const [confirmedBooking, setConfirmedBooking] =
    useState<MakeupBooking | null>(null);

  const loadStaticOptions = async () => {
    setLoadingInitial(true);
    try {
      const [cList, bList, myBookings] = await Promise.all([
        academicApi.listCourses(),
        academicApi.listBatches(),
        bookingsApi.list({ teacher_id: teacher.id }),
      ]);
      setCourses(cList);
      setBatches(bList);
      setTeacherBookings(myBookings);
      if (cList[0] && !selectedCourseId) setSelectedCourseId(String(cList[0].id));
      if (bList[0] && !selectedBatchId) setSelectedBatchId(String(bList[0].id));
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setLoadingInitial(false);
    }
  };

  const loadDateSchedule = async (dateStr: string) => {
    if (!dateStr) return;
    setLoadingDateData(true);
    setError(null);
    setErrorDetails([]);
    try {
      const [avail, ttDay, dateBookings, myBookings] = await Promise.all([
        roomsApi.getAvailability({ target_date: dateStr }),
        timetablesApi.list({ target_date: dateStr }),
        bookingsApi.list({ booking_date: dateStr, status: "SCHEDULED" }),
        bookingsApi.list({ teacher_id: teacher.id }),
      ]);
      setAvailability(avail);
      setTimetablesForDate(ttDay);
      setActiveBookingsForDate(dateBookings);
      setTeacherBookings(myBookings);
      setPsoResult(null);
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setLoadingDateData(false);
    }
  };

  useEffect(() => {
    void loadStaticOptions();
    void loadDateSchedule(bookingDate);
  }, [teacher.id]);

  const selectedBatch = useMemo(
    () => batches.find((b) => String(b.id) === selectedBatchId) ?? null,
    [batches, selectedBatchId],
  );

  // Regular timetable entries on the selected date affecting the logged-in teacher or chosen batch
  const relevantTimetableWarnings = useMemo(() => {
    if (!selectedBatch) return [];
    return timetablesForDate.filter(
      (tt) => tt.teacher_id === teacher.id || tt.batch_id === selectedBatch.id,
    );
  }, [timetablesForDate, teacher.id, selectedBatch]);

  const allClassrooms = useMemo(() => {
    if (!availability) return [];
    return availability.floors.flatMap((fl) =>
      fl.classrooms.map((c) => ({ ...c.classroom, floorName: fl.floor.name })),
    );
  }, [availability]);

  const handleRunPso = () => {
    if (!availability || !selectedBatch) return;
    const result = runSlotOptimizationPSO({
      availability,
      regularTimetablesForDay: timetablesForDate,
      activeBookingsForDate,
      teacherId: teacher.id,
      batch: selectedBatch,
    });
    setPsoResult(result);
    if (result.bestCandidate) {
      setSelectedRoom(result.bestCandidate.classroom);
      setStartTime(result.bestCandidate.slot.start_time);
      setEndTime(result.bestCandidate.slot.end_time);
    }
  };

  const handleSelectSlot = (classroom: Classroom, slot: SlotAvailability) => {
    setSelectedRoom(classroom);
    setStartTime(slot.start_time);
    setEndTime(slot.end_time);
    setConfirmedBooking(null);
    setError(null);
    setErrorDetails([]);
  };

  const handleSelectPsoRecommendation = (rec: PsoCandidateRecommendation) => {
    setSelectedRoom(rec.classroom);
    setStartTime(rec.slot.start_time);
    setEndTime(rec.slot.end_time);
    setConfirmedBooking(null);
  };

  const toSeconds = (val: string) => (val.length === 5 ? `${val}:00` : val);

  const handleSubmitBooking = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedRoom || !selectedCourseId || !selectedBatchId) {
      setError("Please select a course, batch, classroom, and time slot.");
      return;
    }

    setSubmitting(true);
    setError(null);
    setErrorDetails([]);
    setConfirmedBooking(null);

    try {
      const created = await bookingsApi.create({
        booking_date: bookingDate,
        start_time: toSeconds(startTime),
        end_time: toSeconds(endTime),
        teacher_id: teacher.id,
        course_id: Number(selectedCourseId),
        batch_id: Number(selectedBatchId),
        room_id: selectedRoom.id,
        regular_timetable_id: compensatedTimetableId
          ? Number(compensatedTimetableId)
          : null,
        reason: reason.trim() || null,
      });

      setConfirmedBooking(created);
      setReason("");
      await loadDateSchedule(bookingDate);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
        setErrorDetails(err.getConflictMessages());
      } else {
        setError(toErrorMessage(err));
      }
    } finally {
      setSubmitting(false);
    }
  };

  const visibleFloors = useMemo(() => {
    if (!availability) return [];
    if (!floorFilter) return availability.floors;
    return availability.floors.filter(
      (fl) => String(fl.floor.id) === floorFilter,
    );
  }, [availability, floorFilter]);

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <div>
            <h1 className="card-title" style={{ fontSize: "1.3rem" }}>
              Teacher Dashboard — {teacher.full_name}
            </h1>
            <p className="muted" style={{ margin: 0 }}>
              {teacher.employee_code} · {teacher.department} · {teacher.email}
            </p>
          </div>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={onLogout}
          >
            <LogOut size={15} /> Switch / Sign Out
          </button>
        </div>

        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="mk-date">Makeup Class Date</label>
            <input
              id="mk-date"
              type="date"
              value={bookingDate}
              onChange={(e) => {
                setBookingDate(e.target.value);
                setConfirmedBooking(null);
                void loadDateSchedule(e.target.value);
              }}
            />
          </div>

          <div className="form-group">
            <label htmlFor="mk-course">Course / Subject</label>
            <select
              id="mk-course"
              value={selectedCourseId}
              onChange={(e) => setSelectedCourseId(e.target.value)}
            >
              <option value="">Select course</option>
              {courses.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.code} – {c.title}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="mk-batch">Student Batch</label>
            <select
              id="mk-batch"
              value={selectedBatchId}
              onChange={(e) => {
                setSelectedBatchId(e.target.value);
                setPsoResult(null);
              }}
            >
              <option value="">Select batch</option>
              {batches.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.batch_code} – {b.program_name} Sem {b.semester} (
                  {b.student_count} students)
                </option>
              ))}
            </select>
          </div>

          <div className="form-group" style={{ justifyContent: "flex-end" }}>
            <button
              type="button"
              className="btn btn-primary"
              disabled={!availability || !selectedBatch || loadingDateData}
              onClick={handleRunPso}
            >
              <Sparkles size={16} /> Find Optimal Slot (PSO)
            </button>
          </div>
        </div>
      </div>

      {relevantTimetableWarnings.length > 0 && (
        <AlertBanner
          variant="warning"
          title={`Regular Timetable Notice (${availability?.day_of_week ?? ""})`}
          message="The selected teacher or student batch already has scheduled regular classes on this weekday. Avoid overlapping these time windows:"
          details={relevantTimetableWarnings.map(
            (tt) =>
              `${tt.start_time.slice(0, 5)}–${tt.end_time.slice(0, 5)}: ` +
              `${tt.course?.code ?? `Course #${tt.course_id}`} (${tt.batch?.batch_code ?? `Batch #${tt.batch_id}`}) ` +
              `in ${tt.room?.name ?? `Room #${tt.room_id}`} with ${tt.teacher?.full_name ?? `Teacher #${tt.teacher_id}`}`,
          )}
        />
      )}

      {error && (
        <AlertBanner
          variant="error"
          title="Booking Rejected by Server"
          message={error}
          details={errorDetails}
          onDismiss={() => {
            setError(null);
            setErrorDetails([]);
          }}
        />
      )}

      {confirmedBooking && (
        <AlertBanner
          variant="success"
          title={`Makeup Class Confirmed — Booking #${confirmedBooking.id}`}
          message={
            `${confirmedBooking.course?.code ?? "Course"} for ${confirmedBooking.batch?.batch_code ?? "Batch"} ` +
            `booked on ${confirmedBooking.booking_date} (${confirmedBooking.start_time.slice(0, 5)}–${confirmedBooking.end_time.slice(0, 5)}) ` +
            `in ${confirmedBooking.room?.name ?? `Room #${confirmedBooking.room_id}`}.`
          }
          onDismiss={() => setConfirmedBooking(null)}
        />
      )}

      <PsoRecommenderCard
        result={psoResult}
        selectedRoomId={selectedRoom?.id ?? null}
        selectedStartTime={startTime}
        onSelectRecommendation={handleSelectPsoRecommendation}
      />

      <div className="card">
        <div className="card-header">
          <div>
            <h2 className="card-title">
              Available Floors, Classrooms & Time Slots
            </h2>
            <p className="muted" style={{ margin: 0 }}>
              {availability
                ? `${availability.target_date} (${availability.day_of_week}) — click a green slot to select it.`
                : "Select a date to view classrooms."}
            </p>
          </div>
          {availability && (
            <select
              aria-label="Filter by floor"
              style={{ width: "auto" }}
              value={floorFilter}
              onChange={(e) => setFloorFilter(e.target.value)}
            >
              <option value="">All Floors</option>
              {availability.floors.map((fl) => (
                <option key={fl.floor.id} value={fl.floor.id}>
                  {fl.floor.name}
                </option>
              ))}
            </select>
          )}
        </div>

        {loadingInitial || loadingDateData ? (
          <p className="muted">Loading classroom availability...</p>
        ) : visibleFloors.length === 0 ? (
          <p className="muted">
            No active floors/classrooms available. Ask an administrator to add or
            seed rooms.
          </p>
        ) : (
          visibleFloors.map((fl) => (
            <div key={fl.floor.id} style={{ marginBottom: "1.1rem" }}>
              <h3 style={{ margin: "0 0 0.5rem 0", fontSize: "1rem" }}>
                {fl.floor.name}
              </h3>
              <div className="grid-2">
                {fl.classrooms.map((entry) => (
                  <div
                    key={entry.classroom.id}
                    className="card"
                    style={{ marginTop: 0, padding: "0.9rem" }}
                  >
                    <div className="card-header" style={{ marginBottom: "0.35rem" }}>
                      <strong>
                        {entry.classroom.name} (#{entry.classroom.room_number})
                      </strong>
                      <div className="flex-row">
                        <StatusBadge
                          variant="info"
                          label={`Cap ${entry.classroom.capacity}`}
                        />
                        <StatusBadge
                          variant={
                            entry.has_available_slots ? "success" : "danger"
                          }
                          label={`${entry.available_slot_count} free`}
                        />
                      </div>
                    </div>
                    <div className="muted" style={{ fontSize: "0.8rem" }}>
                      {entry.classroom.room_type}
                    </div>
                    <div className="slots-grid">
                      {entry.slots.map((slot) => {
                        const isSelected =
                          selectedRoom?.id === entry.classroom.id &&
                          startTime === slot.start_time &&
                          endTime === slot.end_time;

                        return (
                          <button
                            key={`${entry.classroom.id}-${slot.start_time}`}
                            type="button"
                            disabled={!slot.is_available}
                            title={
                              slot.is_available
                                ? "Click to select this slot"
                                : slot.conflict_detail ?? "Unavailable"
                            }
                            className={`slot-btn ${
                              isSelected
                                ? "selected"
                                : slot.is_available
                                  ? "available"
                                  : "occupied"
                            }`}
                            onClick={() =>
                              handleSelectSlot(entry.classroom, slot)
                            }
                          >
                            <div>
                              <strong>
                                {slot.start_time.slice(0, 5)} –{" "}
                                {slot.end_time.slice(0, 5)}
                              </strong>
                            </div>
                            <div>
                              {slot.is_available
                                ? isSelected
                                  ? "Selected"
                                  : "Available"
                                : slot.conflict_source === "regular_timetable"
                                  ? "Regular Lecture"
                                  : "Booked"}
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))
        )}
      </div>

      <div className="card">
        <div className="card-header">
          <h2 className="card-title">Confirm Makeup Class Booking</h2>
        </div>
        <form onSubmit={(e) => void handleSubmitBooking(e)} className="form-grid">
          <div className="form-group">
            <label htmlFor="bk-room">Selected Classroom</label>
            <select
              id="bk-room"
              required
              value={selectedRoom ? String(selectedRoom.id) : ""}
              onChange={(e) => {
                const match =
                  allClassrooms.find((r) => String(r.id) === e.target.value) ??
                  null;
                setSelectedRoom(match);
              }}
            >
              <option value="">Select classroom</option>
              {allClassrooms.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.name} ({r.floorName} · Cap {r.capacity})
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="bk-start">Start Time</label>
            <input
              id="bk-start"
              type="time"
              step="1"
              required
              value={startTime.slice(0, 5)}
              onChange={(e) => setStartTime(`${e.target.value}:00`)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="bk-end">End Time</label>
            <input
              id="bk-end"
              type="time"
              step="1"
              required
              value={endTime.slice(0, 5)}
              onChange={(e) => setEndTime(`${e.target.value}:00`)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="bk-tt">
              Compensating Regular Slot (optional)
            </label>
            <select
              id="bk-tt"
              value={compensatedTimetableId}
              onChange={(e) => setCompensatedTimetableId(e.target.value)}
            >
              <option value="">None (standalone makeup)</option>
              {timetablesForDate.map((tt) => (
                <option key={tt.id} value={tt.id}>
                  #{tt.id} · {tt.day_of_week} {tt.start_time.slice(0, 5)} (
                  {tt.course?.code ?? `Course #${tt.course_id}`})
                </option>
              ))}
            </select>
          </div>

          <div className="form-group" style={{ gridColumn: "1 / -1" }}>
            <label htmlFor="bk-reason">Reason / Notes</label>
            <input
              id="bk-reason"
              type="text"
              maxLength={255}
              placeholder="e.g. Compensating missed lecture from public holiday"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
            />
          </div>

          <div style={{ gridColumn: "1 / -1" }}>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={submitting || !selectedRoom || !selectedCourseId || !selectedBatchId}
            >
              <CalendarCheck2 size={16} />
              {submitting ? "Submitting Booking..." : "Book Makeup Class"}
            </button>
          </div>
        </form>
      </div>

      <TeacherBookingsList
        bookings={teacherBookings}
        loading={loadingInitial}
        onBookingCancelled={() => loadDateSchedule(bookingDate)}
      />
    </div>
  );
};
