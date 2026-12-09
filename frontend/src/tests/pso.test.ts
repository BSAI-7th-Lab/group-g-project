import { describe, expect, it } from "vitest";
import { runSlotOptimizationPSO } from "../pso/slotOptimizer";
import type {
  AvailabilityResponse,
  Classroom,
  Floor,
  MakeupBooking,
  RegularTimetable,
  StudentBatch,
} from "../types/api";

const makeFloor = (id: number, floorNumber: number): Floor => ({
  id,
  floor_number: floorNumber,
  name: `Floor ${floorNumber}`,
  description: null,
  created_at: "2026-12-01T00:00:00Z",
});

const makeRoom = (
  id: number,
  floorId: number,
  roomNumber: string,
  capacity: number,
): Classroom => ({
  id,
  floor_id: floorId,
  room_number: roomNumber,
  name: `Room ${roomNumber}`,
  capacity,
  room_type: "Lecture Hall",
  is_active: true,
  created_at: "2026-12-01T00:00:00Z",
});

const makeBatch = (id: number, count: number): StudentBatch => ({
  id,
  program_name: "BS Artificial Intelligence",
  semester: 7,
  section: "A",
  batch_code: "BSAI-7A",
  student_count: count,
  created_at: "2026-12-01T00:00:00Z",
});

describe("Particle Swarm Optimization (PSO) Slot Recommender", () => {
  it("avoids occupied/conflicting slots and selects best-fit classroom capacity", () => {
    const f1 = makeFloor(1, 1);
    const f2 = makeFloor(2, 2);

    const smallRoom = makeRoom(1, 1, "101", 25); // too small for 40 students
    const idealRoom = makeRoom(2, 1, "102", 45); // right-sized for 40 students
    const hugeRoom = makeRoom(3, 2, "201", 120); // oversized

    const slotsTemplate = (roomId: number) => [
      {
        start_time: "08:30:00",
        end_time: "10:00:00",
        is_available: roomId !== 2, // Room 102 slot 0 occupied by room booking
        conflict_source: roomId === 2 ? "makeup_booking" : null,
        conflict_detail: roomId === 2 ? "Room booked" : null,
      },
      {
        start_time: "10:00:00",
        end_time: "11:30:00",
        is_available: true,
        conflict_source: null,
        conflict_detail: null,
      },
      {
        start_time: "11:30:00",
        end_time: "13:00:00",
        is_available: true,
        conflict_source: null,
        conflict_detail: null,
      },
    ];

    const availability: AvailabilityResponse = {
      target_date: "2026-12-07",
      day_of_week: "Monday",
      floors: [
        {
          floor: f1,
          classrooms: [
            {
              classroom: smallRoom,
              has_available_slots: true,
              available_slot_count: 3,
              slots: slotsTemplate(1),
            },
            {
              classroom: idealRoom,
              has_available_slots: true,
              available_slot_count: 2,
              slots: slotsTemplate(2),
            },
          ],
        },
        {
          floor: f2,
          classrooms: [
            {
              classroom: hugeRoom,
              has_available_slots: true,
              available_slot_count: 3,
              slots: slotsTemplate(3),
            },
          ],
        },
      ],
    };

    // Teacher 10 has regular class at 10:00-11:30, so PSO must skip 10:00-11:30 and pick 11:30-13:00 in Room 102!
    const regularTimetablesForDay: RegularTimetable[] = [
      {
        id: 1,
        day_of_week: "Monday",
        start_time: "10:00:00",
        end_time: "11:30:00",
        teacher_id: 10,
        course_id: 1,
        batch_id: 99,
        room_id: 99,
        created_at: "2026-12-01T00:00:00Z",
        teacher: null,
        course: null,
        batch: null,
        room: null,
      },
    ];

    const result = runSlotOptimizationPSO({
      availability,
      regularTimetablesForDay,
      activeBookingsForDate: [] as MakeupBooking[],
      teacherId: 10,
      batch: makeBatch(1, 40),
      swarmSize: 20,
      iterations: 25,
      seed: 7,
    });

    expect(result.bestCandidate).not.toBeNull();
    expect(result.bestCandidate?.isFeasible).toBe(true);
    expect(result.bestCandidate?.classroom.id).toBe(idealRoom.id);
    expect(result.bestCandidate?.slot.start_time).toBe("11:30:00");
    expect(result.convergenceHistory.length).toBe(26);
    expect(result.convergenceHistory[25]).toBeLessThanOrEqual(
      result.convergenceHistory[0],
    );
  });

  it("returns null bestCandidate when all slots have hard conflicts", () => {
    const f1 = makeFloor(1, 1);
    const room = makeRoom(1, 1, "101", 45);
    const availability: AvailabilityResponse = {
      target_date: "2026-12-07",
      day_of_week: "Monday",
      floors: [
        {
          floor: f1,
          classrooms: [
            {
              classroom: room,
              has_available_slots: false,
              available_slot_count: 0,
              slots: [
                {
                  start_time: "08:30:00",
                  end_time: "10:00:00",
                  is_available: false,
                  conflict_source: "regular_timetable",
                  conflict_detail: "Occupied",
                },
              ],
            },
          ],
        },
      ],
    };

    const result = runSlotOptimizationPSO({
      availability,
      regularTimetablesForDay: [],
      activeBookingsForDate: [],
      teacherId: 1,
      batch: makeBatch(1, 40),
    });

    expect(result.bestCandidate).toBeNull();
    expect(result.feasibleCount).toBe(0);
    expect(result.recommendations[0].isFeasible).toBe(false);
  });
});
