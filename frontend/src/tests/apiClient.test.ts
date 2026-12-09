import { describe, expect, it } from "vitest";
import {
  ApiClientError,
  buildQueryString,
  toErrorMessage,
} from "../api/client";

describe("Frontend API Client Utilities", () => {
  it("builds clean query strings omitting null/undefined/empty params", () => {
    const qs = buildQueryString({
      target_date: "2026-12-07",
      floor_id: 1,
      only_available: true,
      empty: "",
      missing: undefined,
      nothing: null,
    });

    expect(qs).toBe("?target_date=2026-12-07&floor_id=1&only_available=true");
    expect(buildQueryString({})).toBe("");
  });

  it("extracts conflict messages from structured FastAPI 409 error responses", () => {
    const err = new ApiClientError(
      409,
      "BOOKING_CONFLICT",
      "Booking conflict detected",
      {
        conflicts: [
          {
            type: "ROOM_BOOKING_CONFLICT",
            source: "makeup_booking",
            conflicting_id: 4,
            message: "Room 1 is already booked.",
          },
        ],
      },
    );

    expect(err.getConflictMessages()).toEqual(["Room 1 is already booked."]);
    expect(toErrorMessage(err)).toContain("Room 1 is already booked.");
  });
});
