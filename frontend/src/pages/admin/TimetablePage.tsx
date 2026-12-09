import React, { useEffect, useState } from "react";
import { Pencil, Plus, Trash2 } from "lucide-react";
import { academicApi } from "../../api/academic";
import { toErrorMessage } from "../../api/client";
import { roomsApi } from "../../api/rooms";
import { timetablesApi } from "../../api/timetables";
import { AlertBanner } from "../../components/AlertBanner";
import type {
  ClassroomWithFloor,
  Course,
  DayOfWeek,
  RegularTimetable,
  StudentBatch,
  Teacher,
} from "../../types/api";

const DAYS: DayOfWeek[] = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];

export const TimetablePage: React.FC = () => {
  const [entries, setEntries] = useState<RegularTimetable[]>([]);
  const [teachers, setTeachers] = useState<Teacher[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [batches, setBatches] = useState<StudentBatch[]>([]);
  const [rooms, setRooms] = useState<ClassroomWithFloor[]>([]);

  const [filterDay, setFilterDay] = useState<string>("");
  const [filterBatchId, setFilterBatchId] = useState<string>("");

  const [dayOfWeek, setDayOfWeek] = useState<DayOfWeek>("Monday");
  const [startTime, setStartTime] = useState("08:30");
  const [endTime, setEndTime] = useState("10:00");
  const [teacherId, setTeacherId] = useState("");
  const [courseId, setCourseId] = useState("");
  const [batchId, setBatchId] = useState("");
  const [roomId, setRoomId] = useState("");
  const [editingId, setEditingId] = useState<number | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadReferenceData = async () => {
    const [t, c, b, r] = await Promise.all([
      academicApi.listTeachers(),
      academicApi.listCourses(),
      academicApi.listBatches(),
      roomsApi.listClassrooms({ is_active: true }),
    ]);
    setTeachers(t);
    setCourses(c);
    setBatches(b);
    setRooms(r);
    if (t[0] && !teacherId) setTeacherId(String(t[0].id));
    if (c[0] && !courseId) setCourseId(String(c[0].id));
    if (b[0] && !batchId) setBatchId(String(b[0].id));
    if (r[0] && !roomId) setRoomId(String(r[0].id));
  };

  const loadTimetables = async (day = filterDay, batch = filterBatchId) => {
    setLoading(true);
    setError(null);
    try {
      const data = await timetablesApi.list({
        day_of_week: (day || undefined) as DayOfWeek | undefined,
        batch_id: batch ? Number(batch) : undefined,
      });
      setEntries(data);
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void (async () => {
      try {
        await loadReferenceData();
        await loadTimetables("", "");
      } catch (err) {
        setError(toErrorMessage(err));
        setLoading(false);
      }
    })();
  }, []);

  const toSecondsFmt = (hhmm: string) =>
    hhmm.length === 5 ? `${hhmm}:00` : hhmm;

  const resetForm = () => {
    setEditingId(null);
    setDayOfWeek("Monday");
    setStartTime("08:30");
    setEndTime("10:00");
    if (teachers[0]) setTeacherId(String(teachers[0].id));
    if (courses[0]) setCourseId(String(courses[0].id));
    if (batches[0]) setBatchId(String(batches[0].id));
    if (rooms[0]) setRoomId(String(rooms[0].id));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    const payload = {
      day_of_week: dayOfWeek,
      start_time: toSecondsFmt(startTime),
      end_time: toSecondsFmt(endTime),
      teacher_id: Number(teacherId),
      course_id: Number(courseId),
      batch_id: Number(batchId),
      room_id: Number(roomId),
    };
    try {
      if (editingId !== null) {
        await timetablesApi.update(editingId, payload);
        setSuccess(`Regular timetable entry #${editingId} updated.`);
        resetForm();
      } else {
        await timetablesApi.create(payload);
        setSuccess("Regular timetable entry created.");
      }
      await loadTimetables();
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  const handleDelete = async (id: number) => {
    setError(null);
    setSuccess(null);
    try {
      await timetablesApi.remove(id);
      setSuccess(`Deleted regular timetable slot #${id}.`);
      await loadTimetables();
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
          <h1 className="card-title" style={{ fontSize: "1.15rem" }}>
            {editingId !== null
              ? `Edit Regular Timetable Entry #${editingId}`
              : "Add Regular Timetable Entry"}
          </h1>
          {editingId !== null && (
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={resetForm}
            >
              Cancel Edit
            </button>
          )}
        </div>
        <form onSubmit={(e) => void handleSubmit(e)} className="form-grid">
          <div className="form-group">
            <label htmlFor="tt-day">Day of Week</label>
            <select
              id="tt-day"
              value={dayOfWeek}
              onChange={(e) => setDayOfWeek(e.target.value as DayOfWeek)}
            >
              {DAYS.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="tt-start">Start Time</label>
            <input
              id="tt-start"
              type="time"
              required
              value={startTime}
              onChange={(e) => setStartTime(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="tt-end">End Time</label>
            <input
              id="tt-end"
              type="time"
              required
              value={endTime}
              onChange={(e) => setEndTime(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="tt-teacher">Teacher</label>
            <select
              id="tt-teacher"
              required
              value={teacherId}
              onChange={(e) => setTeacherId(e.target.value)}
            >
              <option value="">Select teacher</option>
              {teachers.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.full_name} ({t.employee_code})
                </option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="tt-course">Course</label>
            <select
              id="tt-course"
              required
              value={courseId}
              onChange={(e) => setCourseId(e.target.value)}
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
            <label htmlFor="tt-batch">Student Batch</label>
            <select
              id="tt-batch"
              required
              value={batchId}
              onChange={(e) => setBatchId(e.target.value)}
            >
              <option value="">Select batch</option>
              {batches.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.batch_code} ({b.program_name} Sem {b.semester})
                </option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="tt-room">Classroom</label>
            <select
              id="tt-room"
              required
              value={roomId}
              onChange={(e) => setRoomId(e.target.value)}
            >
              <option value="">Select classroom</option>
              {rooms.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.name} (#{r.room_number})
                </option>
              ))}
            </select>
          </div>
          <div
            className="form-group"
            style={{ justifyContent: "flex-end" }}
          >
            <button
              type="submit"
              className="btn btn-primary"
              disabled={!teacherId || !courseId || !batchId || !roomId}
            >
              <Plus size={16} />
              {editingId !== null ? "Update Timetable Slot" : "Add Timetable Slot"}
            </button>
          </div>
        </form>
      </div>

      <div className="card">
        <div className="card-header">
          <h2 className="card-title">Regular University Timetables ({entries.length})</h2>
          <div className="flex-row">
            <select
              aria-label="Filter by day"
              style={{ width: "auto" }}
              value={filterDay}
              onChange={(e) => {
                setFilterDay(e.target.value);
                void loadTimetables(e.target.value, filterBatchId);
              }}
            >
              <option value="">All Days</option>
              {DAYS.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
            <select
              aria-label="Filter by batch"
              style={{ width: "auto" }}
              value={filterBatchId}
              onChange={(e) => {
                setFilterBatchId(e.target.value);
                void loadTimetables(filterDay, e.target.value);
              }}
            >
              <option value="">All Batches</option>
              {batches.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.batch_code}
                </option>
              ))}
            </select>
          </div>
        </div>

        {loading ? (
          <p className="muted">Loading regular timetables...</p>
        ) : entries.length === 0 ? (
          <p className="muted">No regular timetable entries match the filter.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Day</th>
                  <th>Time</th>
                  <th>Room</th>
                  <th>Course</th>
                  <th>Batch</th>
                  <th>Teacher</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {entries.map((item) => (
                  <tr key={item.id}>
                    <td>{item.day_of_week}</td>
                    <td>
                      {item.start_time.slice(0, 5)} – {item.end_time.slice(0, 5)}
                    </td>
                    <td>{item.room ? item.room.name : `Room #${item.room_id}`}</td>
                    <td>
                      {item.course
                        ? `${item.course.code} (${item.course.title})`
                        : `Course #${item.course_id}`}
                    </td>
                    <td>
                      {item.batch ? item.batch.batch_code : `Batch #${item.batch_id}`}
                    </td>
                    <td>
                      {item.teacher
                        ? item.teacher.full_name
                        : `Teacher #${item.teacher_id}`}
                    </td>
                    <td>
                      <div className="flex-row">
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => {
                            setEditingId(item.id);
                            setDayOfWeek(item.day_of_week);
                            setStartTime(item.start_time.slice(0, 5));
                            setEndTime(item.end_time.slice(0, 5));
                            setTeacherId(String(item.teacher_id));
                            setCourseId(String(item.course_id));
                            setBatchId(String(item.batch_id));
                            setRoomId(String(item.room_id));
                          }}
                        >
                          <Pencil size={13} /> Edit
                        </button>
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          onClick={() => void handleDelete(item.id)}
                        >
                          <Trash2 size={13} /> Delete
                        </button>
                      </div>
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
