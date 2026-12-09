import { apiRequest } from "./client";
import type {
  DayOfWeek,
  RegularTimetable,
  RegularTimetableCreate,
  RegularTimetableUpdate,
  SeedResult,
} from "../types/api";

export const timetablesApi = {
  list: (
    filters?: {
      day_of_week?: DayOfWeek;
      target_date?: string;
      room_id?: number;
      teacher_id?: number;
      batch_id?: number;
      course_id?: number;
    },
    baseUrl?: string,
  ) =>
    apiRequest<RegularTimetable[]>("/api/v1/timetables", {
      query: filters,
      baseUrl,
    }),

  get: (timetableId: number, baseUrl?: string) =>
    apiRequest<RegularTimetable>(`/api/v1/timetables/${timetableId}`, {
      baseUrl,
    }),

  create: (payload: RegularTimetableCreate, baseUrl?: string) =>
    apiRequest<RegularTimetable>("/api/v1/timetables", {
      method: "POST",
      body: payload,
      baseUrl,
    }),

  update: (
    timetableId: number,
    payload: RegularTimetableUpdate,
    baseUrl?: string,
  ) =>
    apiRequest<RegularTimetable>(`/api/v1/timetables/${timetableId}`, {
      method: "PATCH",
      body: payload,
      baseUrl,
    }),

  remove: (timetableId: number, baseUrl?: string) =>
    apiRequest<void>(`/api/v1/timetables/${timetableId}`, {
      method: "DELETE",
      baseUrl,
    }),

  seedUniversityData: (baseUrl?: string) =>
    apiRequest<SeedResult>("/api/v1/timetables/seed", {
      method: "POST",
      baseUrl,
    }),
};
