/**
 * Discrete Particle Swarm Optimization (PSO) for Makeup Class Room & Slot Allocation.
 *
 * Role: Advisory recommender integrated into Huzaifa's Swarm Intelligence module.
 * It NEVER bypasses backend validation — final confirmation always passes through
 * `POST /api/v1/bookings` so SQLite + FastAPI enforce hard scheduling constraints.
 */

import type {
  AvailabilityResponse,
  Classroom,
  Floor,
  MakeupBooking,
  RegularTimetable,
  SlotAvailability,
  StudentBatch,
} from "../types/api";

export interface PsoOptimizationInput {
  availability: AvailabilityResponse;
  regularTimetablesForDay: RegularTimetable[];
  activeBookingsForDate: MakeupBooking[];
  teacherId: number;
  batch: StudentBatch;
  swarmSize?: number;
  iterations?: number;
  seed?: number;
  topK?: number;
}

export interface PsoFitnessBreakdown {
  totalCost: number;
  conflictPenalty: number;
  capacityFitPenalty: number;
  utilizationPenalty: number;
  preferencePenalty: number;
}

export interface PsoCandidateRecommendation {
  floor: Floor;
  classroom: Classroom;
  slot: SlotAvailability;
  isFeasible: boolean;
  conflictReasons: string[];
  breakdown: PsoFitnessBreakdown;
}

export interface PsoOptimizationResult {
  recommendations: PsoCandidateRecommendation[];
  bestCandidate: PsoCandidateRecommendation | null;
  feasibleCount: number;
  evaluatedPairs: number;
  swarmSize: number;
  iterations: number;
  convergenceHistory: number[];
}

function createPrng(seed: number): () => number {
  let state = seed >>> 0 || 1;
  return () => {
    state = (1664525 * state + 1013904223) >>> 0;
    return state / 4294967296;
  };
}

function toSeconds(hhmmss: string): number {
  const parts = hhmmss.split(":").map(Number);
  return (parts[0] || 0) * 3600 + (parts[1] || 0) * 60 + (parts[2] || 0);
}

function timesOverlap(
  aStart: string,
  aEnd: string,
  bStart: string,
  bEnd: string,
): boolean {
  return toSeconds(aStart) < toSeconds(bEnd) && toSeconds(aEnd) > toSeconds(bStart);
}

/**
 * Evaluate a single (classroom, timeSlot) candidate under our multi-objective fitness function.
 * Lower totalCost is better.
 */
export function evaluateCandidateFitness(params: {
  floor: Floor;
  classroom: Classroom;
  slot: SlotAvailability;
  slotIndex: number;
  occupiedSlotsInRoom: number;
  batch: StudentBatch;
  teacherId: number;
  regularTimetablesForDay: RegularTimetable[];
  activeBookingsForDate: MakeupBooking[];
}): PsoCandidateRecommendation {
  const {
    floor,
    classroom,
    slot,
    slotIndex,
    occupiedSlotsInRoom,
    batch,
    teacherId,
    regularTimetablesForDay,
    activeBookingsForDate,
  } = params;

  const conflictReasons: string[] = [];
  let conflictPenalty = 0;

  // 1. Room availability (regular timetable or makeup booking on this room)
  if (!slot.is_available) {
    conflictPenalty += 1000;
    conflictReasons.push(
      slot.conflict_detail ?? "Classroom already occupied in this slot.",
    );
  }

  // 2. Teacher & batch regular timetable clashes
  for (const tt of regularTimetablesForDay) {
    if (!timesOverlap(slot.start_time, slot.end_time, tt.start_time, tt.end_time)) {
      continue;
    }
    if (tt.teacher_id === teacherId) {
      conflictPenalty += 1000;
      conflictReasons.push(
        `Teacher has regular lecture (${tt.start_time.slice(0, 5)}-${tt.end_time.slice(0, 5)}).`,
      );
    }
    if (tt.batch_id === batch.id) {
      conflictPenalty += 1000;
      conflictReasons.push(
        `Batch ${batch.batch_code} has regular lecture (${tt.start_time.slice(0, 5)}-${tt.end_time.slice(0, 5)}).`,
      );
    }
  }

  // 3. Teacher & batch active makeup booking clashes
  for (const bk of activeBookingsForDate) {
    if (
      bk.status !== "SCHEDULED" ||
      !timesOverlap(slot.start_time, slot.end_time, bk.start_time, bk.end_time)
    ) {
      continue;
    }
    if (bk.teacher_id === teacherId) {
      conflictPenalty += 1000;
      conflictReasons.push(
        `Teacher already has makeup booking #${bk.id} (${bk.start_time.slice(0, 5)}-${bk.end_time.slice(0, 5)}).`,
      );
    }
    if (bk.batch_id === batch.id) {
      conflictPenalty += 1000;
      conflictReasons.push(
        `Batch ${batch.batch_code} already has makeup booking #${bk.id}.`,
      );
    }
  }

  // 4. Capacity suitability (hard penalty if undersized, mild waste penalty if oversized)
  let capacityFitPenalty = 0;
  if (classroom.capacity < batch.student_count) {
    const deficit = batch.student_count - classroom.capacity;
    conflictPenalty += 500 + deficit * 10;
    conflictReasons.push(
      `Classroom capacity (${classroom.capacity}) is smaller than batch size (${batch.student_count}).`,
    );
  } else {
    const slackRatio = (classroom.capacity - batch.student_count) / Math.max(classroom.capacity, 1);
    capacityFitPenalty = Number((slackRatio * 25).toFixed(2));
  }

  // 5. Classroom utilization balance (prefer less-loaded rooms on that date)
  const utilizationPenalty = occupiedSlotsInRoom * 8;

  // 6. Mild preference for earlier standard slots and lower floors when tied
  const preferencePenalty = Number(
    (slotIndex * 2 + Math.max(0, floor.floor_number - 1) * 1.5).toFixed(2),
  );

  const totalCost = Number(
    (
      conflictPenalty +
      capacityFitPenalty +
      utilizationPenalty +
      preferencePenalty
    ).toFixed(2),
  );

  return {
    floor,
    classroom,
    slot,
    isFeasible: conflictReasons.length === 0,
    conflictReasons: Array.from(new Set(conflictReasons)),
    breakdown: {
      totalCost,
      conflictPenalty,
      capacityFitPenalty,
      utilizationPenalty,
      preferencePenalty,
    },
  };
}

/**
 * Run Particle Swarm Optimization over (classroomIndex, slotIndex) pairs.
 */
export function runSlotOptimizationPSO(
  input: PsoOptimizationInput,
): PsoOptimizationResult {
  const {
    availability,
    regularTimetablesForDay,
    activeBookingsForDate,
    teacherId,
    batch,
    swarmSize = 24,
    iterations = 30,
    seed = 42,
    topK = 5,
  } = input;

  const roomsWithFloor = availability.floors.flatMap((floorEntry) =>
    floorEntry.classrooms.map((roomEntry) => ({
      floor: floorEntry.floor,
      roomEntry,
      occupiedCount: roomEntry.slots.filter((s) => !s.is_available).length,
    })),
  );

  if (roomsWithFloor.length === 0 || roomsWithFloor[0].roomEntry.slots.length === 0) {
    return {
      recommendations: [],
      bestCandidate: null,
      feasibleCount: 0,
      evaluatedPairs: 0,
      swarmSize,
      iterations,
      convergenceHistory: [],
    };
  }

  const numRooms = roomsWithFloor.length;
  const numSlots = roomsWithFloor[0].roomEntry.slots.length;
  const rng = createPrng(seed);

  const cache = new Map<string, PsoCandidateRecommendation>();
  const scoreAt = (rIdx: number, sIdx: number): PsoCandidateRecommendation => {
    const clampedR = Math.max(0, Math.min(numRooms - 1, Math.round(rIdx)));
    const clampedS = Math.max(0, Math.min(numSlots - 1, Math.round(sIdx)));
    const key = `${clampedR}:${clampedS}`;
    const cached = cache.get(key);
    if (cached) return cached;

    const target = roomsWithFloor[clampedR];
    const slot = target.roomEntry.slots[clampedS];
    const evaluated = evaluateCandidateFitness({
      floor: target.floor,
      classroom: target.roomEntry.classroom,
      slot,
      slotIndex: clampedS,
      occupiedSlotsInRoom: target.occupiedCount,
      batch,
      teacherId,
      regularTimetablesForDay,
      activeBookingsForDate,
    });
    cache.set(key, evaluated);
    return evaluated;
  };

  interface Particle {
    pos: [number, number];
    vel: [number, number];
    pBestPos: [number, number];
    pBestCost: number;
  }

  const particles: Particle[] = [];
  let gBestPos: [number, number] = [0, 0];
  let gBestCost = Number.POSITIVE_INFINITY;

  for (let i = 0; i < swarmSize; i += 1) {
    const r = rng() * (numRooms - 1);
    const s = rng() * (numSlots - 1);
    const candidate = scoreAt(r, s);
    const cost = candidate.breakdown.totalCost;

    particles.push({
      pos: [r, s],
      vel: [(rng() - 0.5) * 1.5, (rng() - 0.5) * 1.5],
      pBestPos: [r, s],
      pBestCost: cost,
    });

    if (cost < gBestCost) {
      gBestCost = cost;
      gBestPos = [r, s];
    }
  }

  const inertiaWeight = 0.65;
  const cognitiveC1 = 1.4;
  const socialC2 = 1.4;
  const convergenceHistory: number[] = [gBestCost];

  for (let iter = 0; iter < iterations; iter += 1) {
    for (const p of particles) {
      for (let dim = 0; dim < 2; dim += 1) {
        const r1 = rng();
        const r2 = rng();
        p.vel[dim] =
          inertiaWeight * p.vel[dim] +
          cognitiveC1 * r1 * (p.pBestPos[dim] - p.pos[dim]) +
          socialC2 * r2 * (gBestPos[dim] - p.pos[dim]);

        p.pos[dim] += p.vel[dim];
      }

      p.pos[0] = Math.max(0, Math.min(numRooms - 1, p.pos[0]));
      p.pos[1] = Math.max(0, Math.min(numSlots - 1, p.pos[1]));

      const evaluated = scoreAt(p.pos[0], p.pos[1]);
      const cost = evaluated.breakdown.totalCost;

      if (cost < p.pBestCost) {
        p.pBestCost = cost;
        p.pBestPos = [p.pos[0], p.pos[1]];
      }
      if (cost < gBestCost) {
        gBestCost = cost;
        gBestPos = [p.pos[0], p.pos[1]];
      }
    }
    convergenceHistory.push(gBestCost);
  }

  // Ensure all feasible candidates discovered or in the grid are ranked cleanly
  for (let r = 0; r < numRooms; r += 1) {
    for (let s = 0; s < numSlots; s += 1) {
      scoreAt(r, s);
    }
  }

  const allEvaluated = Array.from(cache.values()).sort(
    (a, b) => a.breakdown.totalCost - b.breakdown.totalCost,
  );
  const feasible = allEvaluated.filter((item) => item.isFeasible);
  const recommendations = (feasible.length > 0 ? feasible : allEvaluated).slice(
    0,
    topK,
  );

  return {
    recommendations,
    bestCandidate: feasible[0] ?? null,
    feasibleCount: feasible.length,
    evaluatedPairs: cache.size,
    swarmSize,
    iterations,
    convergenceHistory,
  };
}
