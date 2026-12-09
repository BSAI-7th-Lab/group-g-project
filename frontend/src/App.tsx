import React, { useEffect, useState } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { academicApi } from "./api/academic";
import { Layout } from "./components/Layout";
import { HomePage } from "./pages/HomePage";
import { AcademicDataPage } from "./pages/admin/AcademicDataPage";
import { AdminBookingsPage } from "./pages/admin/AdminBookingsPage";
import { AdminDashboard } from "./pages/admin/AdminDashboard";
import { AdminLayout } from "./pages/admin/AdminLayout";
import { FloorsRoomsPage } from "./pages/admin/FloorsRoomsPage";
import { TimetablePage } from "./pages/admin/TimetablePage";
import { TeacherDashboard } from "./pages/teacher/TeacherDashboard";
import { TeacherLoginPage } from "./pages/teacher/TeacherLoginPage";
import type { Teacher } from "./types/api";

const TEACHER_STORAGE_KEY = "mcf_active_teacher_id";

const TeacherPortalGate: React.FC = () => {
  const [teacher, setTeacher] = useState<Teacher | null>(null);
  const [restoring, setRestoring] = useState(true);

  useEffect(() => {
    const savedId = localStorage.getItem(TEACHER_STORAGE_KEY);
    if (!savedId) {
      setRestoring(false);
      return;
    }

    void (async () => {
      try {
        const list = await academicApi.listTeachers();
        const found = list.find((t) => String(t.id) === savedId) ?? null;
        if (!found) {
          localStorage.removeItem(TEACHER_STORAGE_KEY);
        }
        setTeacher(found);
      } catch {
        setTeacher(null);
      } finally {
        setRestoring(false);
      }
    })();
  }, []);

  if (restoring) {
    return (
      <div className="card">
        <p className="muted">Restoring teacher session...</p>
      </div>
    );
  }

  if (!teacher) {
    return (
      <TeacherLoginPage
        onLogin={(selected) => {
          localStorage.setItem(TEACHER_STORAGE_KEY, String(selected.id));
          setTeacher(selected);
        }}
      />
    );
  }

  return (
    <TeacherDashboard
      teacher={teacher}
      onLogout={() => {
        localStorage.removeItem(TEACHER_STORAGE_KEY);
        setTeacher(null);
      }}
    />
  );
};

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<HomePage />} />
          <Route path="admin" element={<AdminLayout />}>
            <Route index element={<AdminDashboard />} />
            <Route path="rooms" element={<FloorsRoomsPage />} />
            <Route path="timetables" element={<TimetablePage />} />
            <Route path="bookings" element={<AdminBookingsPage />} />
            <Route path="academic" element={<AcademicDataPage />} />
          </Route>
          <Route path="teacher" element={<TeacherPortalGate />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};

export default App;
