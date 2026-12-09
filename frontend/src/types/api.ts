export type DayOfWeek =
  | "Monday"
  | "Tuesday"
  | "Wednesday"
  | "Thursday"
  | "Friday"
  | "Saturday"
  | "Sunday";

export type BookingStatus = "SCHEDULED" | "CANCELLED";

export type SupportedProgram =
  | "BS Artificial Intelligence"
  | "BS Computer Science";

export interface RootInfo {
  message: string;
  service: string;
  version: string;
  environment: string;
  docs_url: string;
  health_url: string;
}

export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  environment: string;
  database: string;
  timestamp: string;
}

export interface Floor {
  id: number;
  floor_number: number;
  name: string;
  description: string | null;
  created_at: string;
}

export interface Classroom {
  id: number;
  floor_id: number;
  room_number: string;
  name: string;
  capacity: number;
  room_type: string;
  is_active: boolean;
  created_at: string;
}

export interface ClassroomWithFloor extends Classroom {
  floor: Floor | null;
}

export interface FloorWithClassrooms extends Floor {
  classrooms: Classroom[];
}

export interface FloorCreate {
  floor_number: number;
  name: string;
  description?: string | null;
}

export interface FloorUpdate {
  name?: string;
  description?: string | null;
}

export interface ClassroomCreate {
  floor_id: number;
  room_number: string;
  name: string;
  capacity: number;
  room_type: string;
  is_active: boolean;
}

export interface ClassroomUpdate {
  floor_id?: number;
  room_number?: string;
  name?: string;
  capacity?: number;
  room_type?: string;
  is_active?: boolean;
}

export interface SlotAvailability {
  start_time: string;
  end_time: string;
  is_available: boolean;
  conflict_source: string | null;
  conflict_detail: string | null;
}

export interface ClassroomAvailability {
  classroom: Classroom;
  has_available_slots: boolean;
  available_slot_count: number;
  slots: SlotAvailability[];
}

export interface FloorAvailability {
  floor: Floor;
  classrooms: ClassroomAvailability[];
}

export interface AvailabilityResponse {
  target_date: string;
  day_of_week: string;
  floors: FloorAvailability[];
}

export interface Teacher {
  id: number;
  employee_code: string;
  full_name: string;
  email: string;
  department: string;
  created_at: string;
}

export interface TeacherCreate {
  employee_code: string;
  full_name: string;
  email: string;
  department: string;
}

export interface Course {
  id: number;
  code: string;
  title: string;
  credit_hours: number;
  created_at: string;
}

export interface CourseCreate {
  code: string;
  title: string;
  credit_hours: number;
}

export interface StudentBatch {
  id: number;
  program_name: string;
  semester: number;
  section: string;
  batch_code: string;
  student_count: number;
  created_at: string;
}

export interface StudentBatchCreate {
  program_name: SupportedProgram;
  semester: 5 | 7;
  section: string;
  batch_code: string;
  student_count: number;
}

export interface RegularTimetable {
  id: number;
  day_of_week: DayOfWeek;
  start_time: string;
  end_time: string;
  teacher_id: number;
  course_id: number;
  batch_id: number;
  room_id: number;
  created_at: string;
  teacher: Teacher | null;
  course: Course | null;
  batch: StudentBatch | null;
  room: Classroom | null;
}

export interface RegularTimetableCreate {
  day_of_week: DayOfWeek;
  start_time: string;
  end_time: string;
  teacher_id: number;
  course_id: number;
  batch_id: number;
  room_id: number;
}

export type RegularTimetableUpdate = Partial<RegularTimetableCreate>;

export interface MakeupBooking {
  id: number;
  booking_date: string;
  start_time: string;
  end_time: string;
  teacher_id: number;
  course_id: number;
  batch_id: number;
  room_id: number;
  regular_timetable_id: number | null;
  reason: string | null;
  status: BookingStatus;
  cancellation_reason: string | null;
  created_at: string;
  cancelled_at: string | null;
  teacher: Teacher | null;
  course: Course | null;
  batch: StudentBatch | null;
  room: Classroom | null;
  regular_timetable: RegularTimetable | null;
}

export interface MakeupBookingCreate {
  booking_date: string;
  start_time: string;
  end_time: string;
  teacher_id: number;
  course_id: number;
  batch_id: number;
  room_id: number;
  regular_timetable_id?: number | null;
  reason?: string | null;
}

export interface MakeupBookingCancel {
  cancellation_reason?: string | null;
}

export interface BookingConflictItem {
  type: string;
  source: string;
  conflicting_id: number;
  resource_id?: number;
  message: string;
}

export interface SeedResult {
  floors_created?: number;
  classrooms_created?: number;
  teachers_created?: number;
  courses_created?: number;
  batches_created?: number;
  timetables_created?: number;
}
