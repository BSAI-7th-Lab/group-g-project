import React, { useEffect, useState } from "react";
import { Pencil, Plus, Trash2 } from "lucide-react";
import { toErrorMessage } from "../../api/client";
import { roomsApi } from "../../api/rooms";
import { AlertBanner } from "../../components/AlertBanner";
import { StatusBadge } from "../../components/StatusBadge";
import type {
  AvailabilityResponse,
  ClassroomWithFloor,
  FloorWithClassrooms,
} from "../../types/api";

function todayIso(): string {
  return new Date().toISOString().slice(0, 10);
}

export const FloorsRoomsPage: React.FC = () => {
  const [floors, setFloors] = useState<FloorWithClassrooms[]>([]);
  const [classrooms, setClassrooms] = useState<ClassroomWithFloor[]>([]);
  const [availability, setAvailability] = useState<AvailabilityResponse | null>(null);
  const [targetDate, setTargetDate] = useState<string>(todayIso());

  const [loading, setLoading] = useState(true);
  const [availLoading, setAvailLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Floor form state
  const [floorNumber, setFloorNumber] = useState("1");
  const [floorName, setFloorName] = useState("");
  const [floorDesc, setFloorDesc] = useState("");
  const [editingFloorId, setEditingFloorId] = useState<number | null>(null);

  // Classroom form state
  const [roomFloorId, setRoomFloorId] = useState("");
  const [roomNumber, setRoomNumber] = useState("");
  const [roomName, setRoomName] = useState("");
  const [roomCapacity, setRoomCapacity] = useState("50");
  const [roomType, setRoomType] = useState("Lecture Hall");
  const [roomActive, setRoomActive] = useState(true);
  const [editingRoomId, setEditingRoomId] = useState<number | null>(null);

  const loadAll = async () => {
    setLoading(true);
    setError(null);
    try {
      const [fl, cr] = await Promise.all([
        roomsApi.listFloors(),
        roomsApi.listClassrooms(),
      ]);
      setFloors(fl);
      setClassrooms(cr);
      if (fl.length > 0 && !roomFloorId) {
        setRoomFloorId(String(fl[0].id));
      }
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const loadAvailability = async (dateStr: string) => {
    if (!dateStr) return;
    setAvailLoading(true);
    try {
      const data = await roomsApi.getAvailability({ target_date: dateStr });
      setAvailability(data);
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setAvailLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
    void loadAvailability(targetDate);
  }, []);

  const resetFloorForm = () => {
    setEditingFloorId(null);
    setFloorNumber(String(floors.length + 1));
    setFloorName("");
    setFloorDesc("");
  };

  const resetRoomForm = () => {
    setEditingRoomId(null);
    setRoomFloorId(floors[0] ? String(floors[0].id) : "");
    setRoomNumber("");
    setRoomName("");
    setRoomCapacity("50");
    setRoomType("Lecture Hall");
    setRoomActive(true);
  };

  const handleFloorSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      if (editingFloorId !== null) {
        await roomsApi.updateFloor(editingFloorId, {
          name: floorName.trim(),
          description: floorDesc.trim() || null,
        });
        setSuccess("Floor updated successfully.");
      } else {
        await roomsApi.createFloor({
          floor_number: Number(floorNumber),
          name: floorName.trim(),
          description: floorDesc.trim() || null,
        });
        setSuccess("Floor created successfully.");
      }
      resetFloorForm();
      await loadAll();
      await loadAvailability(targetDate);
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  const handleDeleteFloor = async (floorId: number) => {
    setError(null);
    setSuccess(null);
    try {
      await roomsApi.deleteFloor(floorId);
      setSuccess("Floor deleted.");
      await loadAll();
      await loadAvailability(targetDate);
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  const handleRoomSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      if (editingRoomId !== null) {
        await roomsApi.updateClassroom(editingRoomId, {
          floor_id: Number(roomFloorId),
          room_number: roomNumber.trim(),
          name: roomName.trim(),
          capacity: Number(roomCapacity),
          room_type: roomType.trim(),
          is_active: roomActive,
        });
        setSuccess("Classroom updated successfully.");
      } else {
        await roomsApi.createClassroom({
          floor_id: Number(roomFloorId),
          room_number: roomNumber.trim(),
          name: roomName.trim(),
          capacity: Number(roomCapacity),
          room_type: roomType.trim(),
          is_active: roomActive,
        });
        setSuccess("Classroom created successfully.");
      }
      resetRoomForm();
      await loadAll();
      await loadAvailability(targetDate);
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  const handleDeleteRoom = async (classroomId: number) => {
    setError(null);
    setSuccess(null);
    try {
      await roomsApi.deleteClassroom(classroomId);
      setSuccess("Classroom deleted.");
      await loadAll();
      await loadAvailability(targetDate);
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

      <div className="grid-2">
        <div className="card" style={{ marginTop: 0 }}>
          <div className="card-header">
            <h2 className="card-title">
              {editingFloorId ? `Edit Floor #${editingFloorId}` : "Add Floor"}
            </h2>
            {editingFloorId && (
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={resetFloorForm}
              >
                Cancel Edit
              </button>
            )}
          </div>
          <form onSubmit={(e) => void handleFloorSubmit(e)} className="form-grid">
            {editingFloorId === null && (
              <div className="form-group">
                <label htmlFor="floor-num">Floor Number</label>
                <input
                  id="floor-num"
                  type="number"
                  min={0}
                  max={50}
                  required
                  value={floorNumber}
                  onChange={(e) => setFloorNumber(e.target.value)}
                />
              </div>
            )}
            <div className="form-group">
              <label htmlFor="floor-name">Floor Name</label>
              <input
                id="floor-name"
                type="text"
                required
                placeholder="e.g. 1st Floor"
                value={floorName}
                onChange={(e) => setFloorName(e.target.value)}
              />
            </div>
            <div className="form-group" style={{ gridColumn: "1 / -1" }}>
              <label htmlFor="floor-desc">Description</label>
              <input
                id="floor-desc"
                type="text"
                placeholder="Optional description"
                value={floorDesc}
                onChange={(e) => setFloorDesc(e.target.value)}
              />
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <button type="submit" className="btn btn-primary">
                <Plus size={16} />
                {editingFloorId ? "Update Floor" : "Create Floor"}
              </button>
            </div>
          </form>
        </div>

        <div className="card" style={{ marginTop: 0 }}>
          <div className="card-header">
            <h2 className="card-title">
              {editingRoomId
                ? `Edit Classroom #${editingRoomId}`
                : "Add Classroom"}
            </h2>
            {editingRoomId && (
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={resetRoomForm}
              >
                Cancel Edit
              </button>
            )}
          </div>
          <form onSubmit={(e) => void handleRoomSubmit(e)} className="form-grid">
            <div className="form-group">
              <label htmlFor="room-floor">Floor</label>
              <select
                id="room-floor"
                required
                value={roomFloorId}
                onChange={(e) => setRoomFloorId(e.target.value)}
              >
                <option value="">Select floor</option>
                {floors.map((fl) => (
                  <option key={fl.id} value={fl.id}>
                    {fl.name} (#{fl.floor_number})
                  </option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="room-number">Room Number</label>
              <input
                id="room-number"
                type="text"
                required
                placeholder="e.g. 105"
                value={roomNumber}
                onChange={(e) => setRoomNumber(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="room-name">Display Name</label>
              <input
                id="room-name"
                type="text"
                required
                placeholder="e.g. AI Lab 105"
                value={roomName}
                onChange={(e) => setRoomName(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="room-cap">Capacity</label>
              <input
                id="room-cap"
                type="number"
                min={1}
                max={500}
                required
                value={roomCapacity}
                onChange={(e) => setRoomCapacity(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="room-type">Room Type</label>
              <select
                id="room-type"
                value={roomType}
                onChange={(e) => setRoomType(e.target.value)}
              >
                <option value="Lecture Hall">Lecture Hall</option>
                <option value="Computer Lab">Computer Lab</option>
                <option value="Seminar Room">Seminar Room</option>
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="room-active">Status</label>
              <select
                id="room-active"
                value={roomActive ? "true" : "false"}
                onChange={(e) => setRoomActive(e.target.value === "true")}
              >
                <option value="true">Active</option>
                <option value="false">Inactive</option>
              </select>
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <button
                type="submit"
                className="btn btn-primary"
                disabled={floors.length === 0}
              >
                <Plus size={16} />
                {editingRoomId ? "Update Classroom" : "Create Classroom"}
              </button>
            </div>
          </form>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h2 className="card-title">Floors ({floors.length})</h2>
        </div>
        {loading ? (
          <p className="muted">Loading floors...</p>
        ) : floors.length === 0 ? (
          <p className="muted">No floors added yet.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Floor #</th>
                  <th>Name</th>
                  <th>Description</th>
                  <th>Classrooms</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {floors.map((fl) => (
                  <tr key={fl.id}>
                    <td>{fl.id}</td>
                    <td>{fl.floor_number}</td>
                    <td>{fl.name}</td>
                    <td>{fl.description || "—"}</td>
                    <td>{fl.classrooms.length}</td>
                    <td>
                      <div className="flex-row">
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => {
                            setEditingFloorId(fl.id);
                            setFloorNumber(String(fl.floor_number));
                            setFloorName(fl.name);
                            setFloorDesc(fl.description ?? "");
                          }}
                        >
                          <Pencil size={13} /> Edit
                        </button>
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          onClick={() => void handleDeleteFloor(fl.id)}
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

      <div className="card">
        <div className="card-header">
          <h2 className="card-title">Classrooms ({classrooms.length})</h2>
        </div>
        {loading ? (
          <p className="muted">Loading classrooms...</p>
        ) : classrooms.length === 0 ? (
          <p className="muted">No classrooms created yet.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Room #</th>
                  <th>Name</th>
                  <th>Floor</th>
                  <th>Type</th>
                  <th>Capacity</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {classrooms.map((rm) => (
                  <tr key={rm.id}>
                    <td>{rm.room_number}</td>
                    <td>{rm.name}</td>
                    <td>{rm.floor ? rm.floor.name : `Floor #${rm.floor_id}`}</td>
                    <td>{rm.room_type}</td>
                    <td>{rm.capacity}</td>
                    <td>
                      <StatusBadge
                        variant={rm.is_active ? "success" : "warning"}
                        label={rm.is_active ? "Active" : "Inactive"}
                      />
                    </td>
                    <td>
                      <div className="flex-row">
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => {
                            setEditingRoomId(rm.id);
                            setRoomFloorId(String(rm.floor_id));
                            setRoomNumber(rm.room_number);
                            setRoomName(rm.name);
                            setRoomCapacity(String(rm.capacity));
                            setRoomType(rm.room_type);
                            setRoomActive(rm.is_active);
                          }}
                        >
                          <Pencil size={13} /> Edit
                        </button>
                        <button
                          type="button"
                          className="btn btn-danger btn-sm"
                          onClick={() => void handleDeleteRoom(rm.id)}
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

      <div className="card">
        <div className="card-header">
          <div>
            <h2 className="card-title">Classroom Availability Explorer</h2>
            <p className="muted" style={{ margin: 0 }}>
              Live slot availability across regular timetables and makeup bookings.
            </p>
          </div>
          <div className="flex-row">
            <input
              type="date"
              aria-label="Availability date"
              style={{ width: "auto" }}
              value={targetDate}
              onChange={(e) => {
                setTargetDate(e.target.value);
                void loadAvailability(e.target.value);
              }}
            />
          </div>
        </div>

        {availLoading ? (
          <p className="muted">Checking classroom availability...</p>
        ) : !availability || availability.floors.length === 0 ? (
          <p className="muted">No active classrooms found.</p>
        ) : (
          <div>
            <p className="muted" style={{ marginTop: 0 }}>
              Showing schedule for <strong>{availability.target_date}</strong> (
              {availability.day_of_week})
            </p>
            {availability.floors.map((fl) => (
              <div key={fl.floor.id} style={{ marginBottom: "1rem" }}>
                <h3 style={{ margin: "0 0 0.5rem 0", fontSize: "0.98rem" }}>
                  {fl.floor.name}
                </h3>
                <div className="grid-2">
                  {fl.classrooms.map((entry) => (
                    <div
                      key={entry.classroom.id}
                      className="card"
                      style={{ marginTop: 0, padding: "0.85rem" }}
                    >
                      <div className="card-header" style={{ marginBottom: "0.35rem" }}>
                        <strong>
                          {entry.classroom.name} (#{entry.classroom.room_number})
                        </strong>
                        <StatusBadge
                          variant={entry.has_available_slots ? "success" : "danger"}
                          label={`${entry.available_slot_count}/${entry.slots.length} free`}
                        />
                      </div>
                      <div className="slots-grid">
                        {entry.slots.map((slot) => (
                          <div
                            key={`${entry.classroom.id}-${slot.start_time}`}
                            className={`slot-btn ${slot.is_available ? "available" : "occupied"}`}
                            style={{ cursor: "default" }}
                            title={slot.conflict_detail ?? "Available"}
                          >
                            <div>
                              <strong>
                                {slot.start_time.slice(0, 5)} –{" "}
                                {slot.end_time.slice(0, 5)}
                              </strong>
                            </div>
                            <div>
                              {slot.is_available
                                ? "Available"
                                : slot.conflict_source === "regular_timetable"
                                  ? "Regular Class"
                                  : "Makeup Booked"}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
