import React, { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { academicApi } from "../../api/academic";
import { toErrorMessage } from "../../api/client";
import { AlertBanner } from "../../components/AlertBanner";
import type {
  Course,
  StudentBatch,
  SupportedProgram,
  Teacher,
} from "../../types/api";

export const AcademicDataPage: React.FC = () => {
  const [teachers, setTeachers] = useState<Teacher[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [batches, setBatches] = useState<StudentBatch[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Teacher form
  const [tCode, setTCode] = useState("");
  const [tName, setTName] = useState("");
  const [tEmail, setTEmail] = useState("");
  const [tDept, setTDept] = useState("Computer Science");

  // Course form
  const [cCode, setCCode] = useState("");
  const [cTitle, setCTitle] = useState("");
  const [cCredits, setCCredits] = useState("3");

  // Batch form
  const [bProgram, setBProgram] = useState<SupportedProgram>(
    "BS Artificial Intelligence",
  );
  const [bSemester, setBSemester] = useState<5 | 7>(5);
  const [bSection, setBSection] = useState("A");
  const [bCode, setBCode] = useState("");
  const [bCount, setBCount] = useState("45");

  const loadAll = async () => {
    setLoading(true);
    setError(null);
    try {
      const [t, c, b] = await Promise.all([
        academicApi.listTeachers(),
        academicApi.listCourses(),
        academicApi.listBatches(),
      ]);
      setTeachers(t);
      setCourses(c);
      setBatches(b);
    } catch (err) {
      setError(toErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, []);

  const handleAddTeacher = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      await academicApi.createTeacher({
        employee_code: tCode.trim(),
        full_name: tName.trim(),
        email: tEmail.trim(),
        department: tDept.trim(),
      });
      setTCode("");
      setTName("");
      setTEmail("");
      setSuccess("Teacher registered.");
      await loadAll();
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  const handleAddCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      await academicApi.createCourse({
        code: cCode.trim(),
        title: cTitle.trim(),
        credit_hours: Number(cCredits),
      });
      setCCode("");
      setCTitle("");
      setSuccess("Course registered.");
      await loadAll();
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  const handleAddBatch = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      await academicApi.createBatch({
        program_name: bProgram,
        semester: bSemester,
        section: bSection.trim(),
        batch_code: bCode.trim(),
        student_count: Number(bCount),
      });
      setBCode("");
      setSuccess("Student batch registered.");
      await loadAll();
    } catch (err) {
      setError(toErrorMessage(err));
    }
  };

  return (
    <div>
      {error && (
        <AlertBanner
          variant="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}
      {success && (
        <AlertBanner
          variant="success"
          message={success}
          onDismiss={() => setSuccess(null)}
        />
      )}

      <div className="grid-2">
        <div className="card" style={{ marginTop: 0 }}>
          <h2 className="card-title" style={{ marginBottom: "0.75rem" }}>
            Register Teacher
          </h2>
          <form onSubmit={(e) => void handleAddTeacher(e)} className="form-grid">
            <div className="form-group">
              <label htmlFor="t-code">Employee Code</label>
              <input
                id="t-code"
                required
                placeholder="FAC-105"
                value={tCode}
                onChange={(e) => setTCode(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="t-name">Full Name</label>
              <input
                id="t-name"
                required
                placeholder="Dr. Zainab Ali"
                value={tName}
                onChange={(e) => setTName(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="t-email">Email</label>
              <input
                id="t-email"
                type="email"
                required
                placeholder="zainab@university.edu"
                value={tEmail}
                onChange={(e) => setTEmail(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="t-dept">Department</label>
              <input
                id="t-dept"
                required
                value={tDept}
                onChange={(e) => setTDept(e.target.value)}
              />
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <button type="submit" className="btn btn-primary">
                <Plus size={16} /> Add Teacher
              </button>
            </div>
          </form>
        </div>

        <div className="card" style={{ marginTop: 0 }}>
          <h2 className="card-title" style={{ marginBottom: "0.75rem" }}>
            Register Course
          </h2>
          <form onSubmit={(e) => void handleAddCourse(e)} className="form-grid">
            <div className="form-group">
              <label htmlFor="c-code">Course Code</label>
              <input
                id="c-code"
                required
                placeholder="AI-305"
                value={cCode}
                onChange={(e) => setCCode(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="c-title">Course Title</label>
              <input
                id="c-title"
                required
                placeholder="Natural Language Processing"
                value={cTitle}
                onChange={(e) => setCTitle(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="c-credits">Credit Hours</label>
              <input
                id="c-credits"
                type="number"
                min={1}
                max={6}
                required
                value={cCredits}
                onChange={(e) => setCCredits(e.target.value)}
              />
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <button type="submit" className="btn btn-primary">
                <Plus size={16} /> Add Course
              </button>
            </div>
          </form>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title" style={{ marginBottom: "0.75rem" }}>
          Register Student Batch
        </h2>
        <form onSubmit={(e) => void handleAddBatch(e)} className="form-grid">
          <div className="form-group">
            <label htmlFor="b-prog">Program</label>
            <select
              id="b-prog"
              value={bProgram}
              onChange={(e) => setBProgram(e.target.value as SupportedProgram)}
            >
              <option value="BS Artificial Intelligence">
                BS Artificial Intelligence
              </option>
              <option value="BS Computer Science">BS Computer Science</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="b-sem">Semester</label>
            <select
              id="b-sem"
              value={bSemester}
              onChange={(e) => setBSemester(Number(e.target.value) as 5 | 7)}
            >
              <option value={5}>5th Semester</option>
              <option value={7}>7th Semester</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="b-sec">Section</label>
            <input
              id="b-sec"
              required
              value={bSection}
              onChange={(e) => setBSection(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="b-code">Batch Code</label>
            <input
              id="b-code"
              required
              placeholder="BSAI-7B"
              value={bCode}
              onChange={(e) => setBCode(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="b-count">Student Count</label>
            <input
              id="b-count"
              type="number"
              min={1}
              max={200}
              required
              value={bCount}
              onChange={(e) => setBCount(e.target.value)}
            />
          </div>
          <div className="form-group" style={{ justifyContent: "flex-end" }}>
            <button type="submit" className="btn btn-primary">
              <Plus size={16} /> Add Batch
            </button>
          </div>
        </form>
      </div>

      <div className="grid-2">
        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "0.75rem" }}>
            Teachers ({teachers.length})
          </h2>
          {loading ? (
            <p className="muted">Loading...</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Code</th>
                    <th>Name</th>
                    <th>Department</th>
                  </tr>
                </thead>
                <tbody>
                  {teachers.map((t) => (
                    <tr key={t.id}>
                      <td>{t.employee_code}</td>
                      <td>
                        {t.full_name}
                        <div className="muted">{t.email}</div>
                      </td>
                      <td>{t.department}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="card">
          <h2 className="card-title" style={{ marginBottom: "0.75rem" }}>
            Courses ({courses.length}) & Batches ({batches.length})
          </h2>
          {loading ? (
            <p className="muted">Loading...</p>
          ) : (
            <>
              <div className="table-wrap" style={{ marginBottom: "1rem" }}>
                <table>
                  <thead>
                    <tr>
                      <th>Code</th>
                      <th>Course Title</th>
                      <th>Credits</th>
                    </tr>
                  </thead>
                  <tbody>
                    {courses.map((c) => (
                      <tr key={c.id}>
                        <td>{c.code}</td>
                        <td>{c.title}</td>
                        <td>{c.credit_hours}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Batch Code</th>
                      <th>Program & Semester</th>
                      <th>Students</th>
                    </tr>
                  </thead>
                  <tbody>
                    {batches.map((b) => (
                      <tr key={b.id}>
                        <td>{b.batch_code}</td>
                        <td>
                          {b.program_name} · Sem {b.semester} ({b.section})
                        </td>
                        <td>{b.student_count}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
