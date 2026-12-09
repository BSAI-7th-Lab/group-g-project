import React from "react";
import { NavLink, Outlet } from "react-router-dom";
import { CalendarClock, GraduationCap, ShieldCheck } from "lucide-react";

export const Layout: React.FC = () => {
  return (
    <div>
      <header className="topbar">
        <NavLink to="/" className="topbar-brand">
          <CalendarClock size={22} />
          <span>University Makeup Class Finder</span>
        </NavLink>
        <nav className="topbar-nav">
          <NavLink
            to="/"
            end
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            Overview
          </NavLink>
          <NavLink
            to="/admin"
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            <span className="flex-row" style={{ gap: "0.35rem" }}>
              <ShieldCheck size={16} /> Admin Portal
            </span>
          </NavLink>
          <NavLink
            to="/teacher"
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            <span className="flex-row" style={{ gap: "0.35rem" }}>
              <GraduationCap size={16} /> Teacher Portal
            </span>
          </NavLink>
        </nav>
      </header>
      <main className="page-container">
        <Outlet />
      </main>
    </div>
  );
};
