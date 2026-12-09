import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { spawn, type ChildProcess } from "node:child_process";
import fs from "node:fs";
import net from "node:net";
import os from "node:os";
import path from "node:path";
import { academicApi } from "../api/academic";
import { bookingsApi } from "../api/bookings";
import { ApiClientError } from "../api/client";
import { roomsApi } from "../api/rooms";
import { systemApi } from "../api/system";
import { timetablesApi } from "../api/timetables";
import { runSlotOptimizationPSO } from "../pso/slotOptimizer";

function getFreePort(): Promise<number> {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.listen(0, "127.0.0.1", () => {
      const address = srv.address();
      if (!address || typeof address === "string") {
        srv.close(() => reject(new Error("Failed to bind free port.")));
        return;
      }
      const { port } = address;
      srv.close(() => resolve(port));
    });
    srv.on("error", reject);
  });
}

describe("End-to-End Frontend API + PSO + FastAPI Backend QA", () => {
  let serverProc: ChildProcess | null = null;
  let tempDir = "";
  let baseUrl = "";

  beforeAll(async () => {
    tempDir = fs.mkdtempSync(path.join(os.tmpdir(), "mcf-e2e-"));
    const dbPath = path.join(tempDir, "e2e.db");
    const port = await getFreePort();
    baseUrl = `http://127.0.0.1:${port}`;

    const backendDir = path.resolve(process.cwd(), "..", "backend");
    const venvPython = path.join(backendDir, "venv", "Scripts", "python.exe");
    const pythonExe = fs.existsSync(venvPython) ? venvPython : "python";

    serverProc = spawn(
      pythonExe,
      [
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        String(port),
      ],
      {
        cwd: backendDir,
        env: {
          ...process.env,
          DATABASE_URL: `sqlite:///${dbPath}`,
          DATABASE_ECHO: "false",
          AUTO_CREATE_TABLES: "true",
        },
        stdio: "pipe",
      },
    );

    const deadline = Date.now() + 20000;
    while (Date.now() < deadline) {
      try {
        const health = await systemApi.getHealth(baseUrl);
        if (health.status === "healthy") return;
      } catch {
        await new Promise((r) => setTimeout(r, 250));
      }
    }
    throw new Error("Backend Uvicorn test server failed to become healthy.");
  }, 30000);

  afterAll(async () => {
    if (serverProc && !serverProc.killed) {
      serverProc.kill();
      await new Promise((r) => setTimeout(r, 300));
    }
    if (tempDir) {
      fs.rmSync(tempDir, { recursive: true, force: true });
    }
  });

  it("executes full Admin, Teacher, PSO, Conflict, and Cancellation workflows", async () => {
    // --- ADMIN WORKFLOW ---
    const floor = await roomsApi.createFloor(
      { floor_number: 1, name: "1st Floor", description: "AI & CS Wing" },
      baseUrl,
    );
    const room1 = await roomsApi.createClassroom(
      {
        floor_id: floor.id,
        room_number: "101",
        name: "Room 101",
        capacity: 50,
        room_type: "Lecture Hall",
        is_active: true,
      },
      baseUrl,
    );
    const room2 = await roomsApi.createClassroom(
      {
        floor_id: floor.id,
        room_number: "102",
        name: "Lab 102",
        capacity: 42,
        room_type: "Computer Lab",
        is_active: true,
      },
      baseUrl,
    );

    const teacher1 = await academicApi.createTeacher(
      {
        employee_code: "FAC-101",
        full_name: "Dr. Ayesha Khan",
        email: "ayesha@uni.edu",
        department: "AI",
      },
      baseUrl,
    );
    const teacher2 = await academicApi.createTeacher(
      {
        employee_code: "FAC-102",
        full_name: "Prof. Bilal Ahmed",
        email: "bilal@uni.edu",
        department: "CS",
      },
      baseUrl,
    );

    const course = await academicApi.createCourse(
      { code: "AI-401", title: "Deep Learning", credit_hours: 3 },
      baseUrl,
    );
    const batch1 = await academicApi.createBatch(
      {
        program_name: "BS Artificial Intelligence",
        semester: 7,
        section: "A",
        batch_code: "BSAI-7A",
        student_count: 40,
      },
      baseUrl,
    );
    const batch2 = await academicApi.createBatch(
      {
        program_name: "BS Computer Science",
        semester: 5,
        section: "A",
        batch_code: "BSCS-5A",
        student_count: 45,
      },
      baseUrl,
    );

    // Regular lecture: Monday 08:30-10:00 in Room 101 for Teacher 1 & BSAI-7A
    const regularSlot = await timetablesApi.create(
      {
        day_of_week: "Monday",
        start_time: "08:30:00",
        end_time: "10:00:00",
        teacher_id: teacher1.id,
        course_id: course.id,
        batch_id: batch1.id,
        room_id: room1.id,
      },
      baseUrl,
    );
    expect(regularSlot.day_of_week).toBe("Monday");

    const updatedSlot = await timetablesApi.update(
      regularSlot.id,
      { room_id: room1.id, start_time: "08:30:00", end_time: "10:00:00" },
      baseUrl,
    );
    expect(updatedSlot.id).toBe(regularSlot.id);

    // --- TEACHER + PSO WORKFLOW (Monday 2026-12-14) ---
    const targetDate = "2026-12-14"; // Monday
    const [availability, ttForDay, bookingsForDate] = await Promise.all([
      roomsApi.getAvailability({ target_date: targetDate }, baseUrl),
      timetablesApi.list({ target_date: targetDate }, baseUrl),
      bookingsApi.list(
        { booking_date: targetDate, status: "SCHEDULED" },
        baseUrl,
      ),
    ]);

    const pso = runSlotOptimizationPSO({
      availability,
      regularTimetablesForDay: ttForDay,
      activeBookingsForDate: bookingsForDate,
      teacherId: teacher1.id,
      batch: batch1,
    });
    expect(pso.bestCandidate).not.toBeNull();
    // 08:30-10:00 clashes with regular lecture, so PSO must recommend >= 10:00 and prefer Lab 102 (cap 42 fits 40)
    expect(pso.bestCandidate?.slot.start_time).toBe("10:00:00");
    expect(pso.bestCandidate?.classroom.id).toBe(room2.id);

    const createdBooking = await bookingsApi.create(
      {
        booking_date: targetDate,
        start_time: pso.bestCandidate!.slot.start_time,
        end_time: pso.bestCandidate!.slot.end_time,
        teacher_id: teacher1.id,
        course_id: course.id,
        batch_id: batch1.id,
        room_id: pso.bestCandidate!.classroom.id,
        regular_timetable_id: regularSlot.id,
        reason: "E2E QA booking",
      },
      baseUrl,
    );
    expect(createdBooking.status).toBe("SCHEDULED");

    // Verify availability reflects newly booked slot
    const refreshedAvail = await roomsApi.getAvailability(
      {
        target_date: targetDate,
        start_time: "10:00:00",
        end_time: "11:30:00",
        only_available: true,
      },
      baseUrl,
    );
    const freeRoomIds = refreshedAvail.floors.flatMap((f) =>
      f.classrooms.map((c) => c.classroom.id),
    );
    expect(freeRoomIds).not.toContain(room2.id);
    expect(freeRoomIds).toContain(room1.id);

    // --- CONFLICT WORKFLOW ---
    // 1. Already-booked classroom -> 409
    await expect(
      bookingsApi.create(
        {
          booking_date: targetDate,
          start_time: "10:00:00",
          end_time: "11:30:00",
          teacher_id: teacher2.id,
          course_id: course.id,
          batch_id: batch2.id,
          room_id: room2.id,
        },
        baseUrl,
      ),
    ).rejects.toMatchObject({ status: 409, code: "BOOKING_CONFLICT" });

    // 2. Conflicting teacher slot -> 409
    await expect(
      bookingsApi.create(
        {
          booking_date: targetDate,
          start_time: "10:30:00",
          end_time: "11:30:00",
          teacher_id: teacher1.id,
          course_id: course.id,
          batch_id: batch2.id,
          room_id: room1.id,
        },
        baseUrl,
      ),
    ).rejects.toMatchObject({ status: 409, code: "BOOKING_CONFLICT" });

    // 3. Batch with regular lecture -> 409
    await expect(
      bookingsApi.create(
        {
          booking_date: targetDate,
          start_time: "08:30:00",
          end_time: "10:00:00",
          teacher_id: teacher2.id,
          course_id: course.id,
          batch_id: batch1.id,
          room_id: room2.id,
        },
        baseUrl,
      ),
    ).rejects.toMatchObject({ status: 409, code: "BOOKING_CONFLICT" });

    // 4. Invalid time range -> 422 VALIDATION_ERROR
    try {
      await bookingsApi.create(
        {
          booking_date: targetDate,
          start_time: "14:00:00",
          end_time: "13:00:00",
          teacher_id: teacher2.id,
          course_id: course.id,
          batch_id: batch2.id,
          room_id: room1.id,
        },
        baseUrl,
      );
      throw new Error("Expected 422 validation error");
    } catch (err) {
      expect(err).toBeInstanceOf(ApiClientError);
      expect((err as ApiClientError).status).toBe(422);
      expect((err as ApiClientError).code).toBe("VALIDATION_ERROR");
    }

    // --- CANCELLATION & ADMIN VIEW ---
    const allBookings = await bookingsApi.list(undefined, baseUrl);
    expect(allBookings.length).toBe(1);

    const cancelled = await bookingsApi.cancel(
      createdBooking.id,
      { cancellation_reason: "QA cleanup" },
      baseUrl,
    );
    expect(cancelled.status).toBe("CANCELLED");

    const afterCancelAvail = await roomsApi.getAvailability(
      {
        target_date: targetDate,
        start_time: "10:00:00",
        end_time: "11:30:00",
        only_available: true,
      },
      baseUrl,
    );
    const freedRoomIds = afterCancelAvail.floors.flatMap((f) =>
      f.classrooms.map((c) => c.classroom.id),
    );
    expect(freedRoomIds).toContain(room2.id);
  });
});
