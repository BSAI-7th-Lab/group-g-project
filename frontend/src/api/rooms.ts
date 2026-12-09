import { apiRequest } from "./client";
import type {
  AvailabilityResponse,
  ClassroomAvailability,
  ClassroomCreate,
  ClassroomUpdate,
  ClassroomWithFloor,
  Floor,
  FloorCreate,
  FloorUpdate,
  FloorWithClassrooms,
  SeedResult,
} from "../types/api";

export const roomsApi = {
  listFloors: (baseUrl?: string) =>
    apiRequest<FloorWithClassrooms[]>("/api/v1/floors", { baseUrl }),

  getFloor: (floorId: number, baseUrl?: string) =>
    apiRequest<FloorWithClassrooms>(`/api/v1/floors/${floorId}`, { baseUrl }),

  createFloor: (payload: FloorCreate, baseUrl?: string) =>
    apiRequest<Floor>("/api/v1/floors", { method: "POST", body: payload, baseUrl }),

  updateFloor: (floorId: number, payload: FloorUpdate, baseUrl?: string) =>
    apiRequest<FloorWithClassrooms>(`/api/v1/floors/${floorId}`, {
      method: "PATCH",
      body: payload,
      baseUrl,
    }),

  deleteFloor: (floorId: number, baseUrl?: string) =>
    apiRequest<void>(`/api/v1/floors/${floorId}`, { method: "DELETE", baseUrl }),

  listClassrooms: (
    filters?: {
      floor_id?: number;
      is_active?: boolean;
      min_capacity?: number;
      room_type?: string;
    },
    baseUrl?: string,
  ) =>
    apiRequest<ClassroomWithFloor[]>("/api/v1/classrooms", {
      query: filters,
      baseUrl,
    }),

  createClassroom: (payload: ClassroomCreate, baseUrl?: string) =>
    apiRequest<ClassroomWithFloor>("/api/v1/classrooms", {
      method: "POST",
      body: payload,
      baseUrl,
    }),

  updateClassroom: (
    classroomId: number,
    payload: ClassroomUpdate,
    baseUrl?: string,
  ) =>
    apiRequest<ClassroomWithFloor>(`/api/v1/classrooms/${classroomId}`, {
      method: "PATCH",
      body: payload,
      baseUrl,
    }),

  deleteClassroom: (classroomId: number, baseUrl?: string) =>
    apiRequest<void>(`/api/v1/classrooms/${classroomId}`, {
      method: "DELETE",
      baseUrl,
    }),

  seedClassrooms: (baseUrl?: string) =>
    apiRequest<SeedResult>("/api/v1/classrooms/seed", {
      method: "POST",
      baseUrl,
    }),

  getAvailability: (
    params: {
      target_date: string;
      floor_id?: number;
      start_time?: string;
      end_time?: string;
      min_capacity?: number;
      only_available?: boolean;
    },
    baseUrl?: string,
  ) =>
    apiRequest<AvailabilityResponse>("/api/v1/rooms/availability", {
      query: params,
      baseUrl,
    }),

  getClassroomSlots: (
    classroomId: number,
    target_date: string,
    baseUrl?: string,
  ) =>
    apiRequest<ClassroomAvailability>(
      `/api/v1/classrooms/${classroomId}/slots`,
      { query: { target_date }, baseUrl },
    ),
};
