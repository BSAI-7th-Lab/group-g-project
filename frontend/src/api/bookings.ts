import { apiRequest } from "./client";
import type {
  BookingStatus,
  MakeupBooking,
  MakeupBookingCancel,
  MakeupBookingCreate,
} from "../types/api";

export const bookingsApi = {
  list: (
    filters?: {
      booking_date?: string;
      teacher_id?: number;
      batch_id?: number;
      course_id?: number;
      room_id?: number;
      status?: BookingStatus;
    },
    baseUrl?: string,
  ) =>
    apiRequest<MakeupBooking[]>("/api/v1/bookings", {
      query: filters,
      baseUrl,
    }),

  get: (bookingId: number, baseUrl?: string) =>
    apiRequest<MakeupBooking>(`/api/v1/bookings/${bookingId}`, { baseUrl }),

  create: (payload: MakeupBookingCreate, baseUrl?: string) =>
    apiRequest<MakeupBooking>("/api/v1/bookings", {
      method: "POST",
      body: payload,
      baseUrl,
    }),

  cancel: (
    bookingId: number,
    payload?: MakeupBookingCancel,
    baseUrl?: string,
  ) =>
    apiRequest<MakeupBooking>(`/api/v1/bookings/${bookingId}/cancel`, {
      method: "PATCH",
      body: payload ?? {},
      baseUrl,
    }),
};
