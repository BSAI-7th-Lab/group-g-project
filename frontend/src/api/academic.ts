import { apiRequest } from "./client";
import type {
  Course,
  CourseCreate,
  StudentBatch,
  StudentBatchCreate,
  Teacher,
  TeacherCreate,
} from "../types/api";

export const academicApi = {
  listTeachers: (baseUrl?: string) =>
    apiRequest<Teacher[]>("/api/v1/teachers", { baseUrl }),

  createTeacher: (payload: TeacherCreate, baseUrl?: string) =>
    apiRequest<Teacher>("/api/v1/teachers", {
      method: "POST",
      body: payload,
      baseUrl,
    }),

  listCourses: (baseUrl?: string) =>
    apiRequest<Course[]>("/api/v1/courses", { baseUrl }),

  createCourse: (payload: CourseCreate, baseUrl?: string) =>
    apiRequest<Course>("/api/v1/courses", {
      method: "POST",
      body: payload,
      baseUrl,
    }),

  listBatches: (
    filters?: { program_name?: string; semester?: number },
    baseUrl?: string,
  ) =>
    apiRequest<StudentBatch[]>("/api/v1/batches", {
      query: filters,
      baseUrl,
    }),

  createBatch: (payload: StudentBatchCreate, baseUrl?: string) =>
    apiRequest<StudentBatch>("/api/v1/batches", {
      method: "POST",
      body: payload,
      baseUrl,
    }),
};
