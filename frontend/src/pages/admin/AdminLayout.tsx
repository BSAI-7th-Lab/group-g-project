import React from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  BookOpen,
  Building2,
  CalendarDays,
  ClipboardList,
  LayoutDashboard,
} from "lucide-react";

export const AdminLayout: React.FC = () => {
  return (
    <div className="admin-shell">
      <aside className="sidebar" aria-label="Admin navigation">
        <div
          style={{
            padding: "0.5rem 0.75rem",
            fontSize: "0.78rem",
            fontWeight: 700,
            textTransform: "uppercase",
            letterSpacing: "0.04em",
            color: "var(--text-muted)",
          }}
        >
          Admin Portal
        </div>
        <NavLink
          to="/admin"
          end
          className={({ isActive }) => `sidebar-link ${isActive ? "active" : ""}`}
        >
          <LayoutDashboard size={17} /> Dashboard
        </NavLink>
        <NavLink
          to="/admin/rooms"
          className={({ isActive }) => `sidebar-link ${isActive ? "active" : ""}`}
        >
          <Building2 size={17} /> Floors & Classrooms
        </NavLink>
        <NavLink
          to="/admin/timetables"
          className={({ isActive }) => `sidebar-link ${isActive ? "active" : ""}`}
        >
          <CalendarDays size={17} /> Regular Timetables
        </NavLink>
        <NavLink
          to="/admin/bookings"
          className={({ isActive }) => `sidebar-link ${isActive ? "active" : ""}`}
        >
          <ClipboardList size={17} /> Makeup Bookings
        </NavLink>
        <NavLink
          to="/admin/academic"
          className={({ isActive }) => `sidebar-link ${isActive ? "active" : ""}`}
        >
          <BookOpen size={17} /> Academic Directory
        </NavLink>
      </aside>
      <div>
        <Outlet />
      </div>
    </div>
  );
};
