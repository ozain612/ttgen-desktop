import os
import time
import mariadb

DB = dict(
    host=os.environ.get('TTGEN_DB_HOST', 'localhost'),
    user=os.environ.get('TTGEN_DB_USER', 'root'),
    password=os.environ.get('TTGEN_DB_PASSWORD', ''),
    database=os.environ.get('TTGEN_DB_NAME', 'school_timetable'),
    connect_timeout=2,
)
_conn = None
_down_until = 0
_last_err = None
# shortcut: one module-level connection + 5s failure cooldown; not thread-safe, upgrade to a pool if the GUI ever goes multithreaded


def _get_conn():
    global _conn, _down_until, _last_err
    if time.monotonic() < _down_until:
        raise mariadb.Error("database unavailable (start_db.bat)")
    if _conn is None:
        _conn = mariadb.connect(**DB)
    else:
        try:
            _conn.ping()
        except mariadb.Error:
            try:
                _conn.close()
            except mariadb.Error:
                pass
            _conn = mariadb.connect(**DB)
    _last_err = None
    return _conn


def _handle_err(e):
    global _conn, _down_until, _last_err
    msg = str(e)
    if msg != _last_err:
        print(f"DB error: {msg}")
        _last_err = msg
    _down_until = time.monotonic() + 5
    try:
        if _conn:
            _conn.rollback()
            _conn.close()
    except mariadb.Error:
        pass
    _conn = None


def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
    try:
        conn = _get_conn()
        cur = conn.cursor()
        cur.execute(query, params or ())
        if commit:
            conn.commit()
            return cur.rowcount
        return cur.fetchone() if fetch_one else cur.fetchall() if fetch_all else None
    except mariadb.Error as e:
        _handle_err(e)
        return None


def execute_many(query, seq):
    try:
        conn = _get_conn()
        cur = conn.cursor()
        cur.executemany(query, seq)
        conn.commit()
        return cur.rowcount
    except mariadb.Error as e:
        _handle_err(e)
        return None


# --- Subjects ---
def add_subject(subject_id, subject_name):
    execute_query("INSERT INTO Subjects (subject_id, subject_name) VALUES (?, ?)", (subject_id, subject_name), commit=True)

def get_all_subjects():
    return execute_query("SELECT subject_id, subject_name FROM Subjects ORDER BY subject_name", fetch_all=True)

def get_subject_by_name(subject_name):
    return execute_query("SELECT subject_id, subject_name FROM Subjects WHERE LOWER(subject_name) = LOWER(?)", (subject_name,), fetch_one=True)


# --- TimeSlots ---
def add_timeslot(timeslot_id, start_time, end_time, is_fixed, fixed_day):
    execute_query("INSERT INTO TimeSlots (timeslot_id, start_time, end_time, is_fixed, fixed_day) VALUES (?, ?, ?, ?, ?)", (timeslot_id, start_time, end_time, is_fixed, fixed_day), commit=True)

def get_all_timeslots():
    return execute_query("SELECT timeslot_id, start_time, end_time, is_fixed, fixed_day FROM TimeSlots ORDER BY start_time", fetch_all=True)

def delete_timeslot(timeslot_id):
    execute_query("DELETE FROM TimeSlots WHERE timeslot_id = ?", (timeslot_id,), commit=True)

def get_period_by_id(slot_id):
    return execute_query("SELECT timeslot_id, start_time, end_time, is_fixed, fixed_day FROM TimeSlots WHERE timeslot_id = ?", (slot_id,), fetch_one=True)

def update_period(timeslot_id, start_time, end_time, is_fixed, fixed_day):
    execute_query("UPDATE TimeSlots SET start_time = ?, end_time = ?, is_fixed = ?, fixed_day = ? WHERE timeslot_id = ?", (start_time, end_time, is_fixed, fixed_day, timeslot_id), commit=True)


# --- Teachers ---
def add_teacher(teacher_id, teacher_name):
    execute_query("INSERT INTO Teachers (teacher_id, teacher_name) VALUES (?, ?)", (teacher_id, teacher_name), commit=True)

def get_all_teachers():
    return execute_query("SELECT teacher_id, teacher_name FROM Teachers ORDER BY teacher_name", fetch_all=True)

def delete_teacher(teacher_id):
    execute_query("DELETE FROM Teachers WHERE teacher_id = ?", (teacher_id,), commit=True)

def update_teacher(teacher_id, new_name):
    execute_query("UPDATE Teachers SET teacher_name = ? WHERE teacher_id = ?", (new_name, teacher_id), commit=True)

def get_teacher_by_id(teacher_id):
    return execute_query("SELECT teacher_id, teacher_name FROM Teachers WHERE teacher_id = ?", (teacher_id,), fetch_one=True)

def get_class_teacher_for(teacher_id):
    return execute_query("SELECT class_id FROM Classes WHERE class_teacher_id = ?", (teacher_id,), fetch_one=True)

def add_teacher_availability(teacher_id, day, timeslot_id):
    execute_query("INSERT INTO Teacher_Availability (teacher_id, day_of_week, timeslot_id) VALUES (?, ?, ?)", (teacher_id, day, timeslot_id), commit=True)

def clear_teacher_availability(teacher_id):
    execute_query("DELETE FROM Teacher_Availability WHERE teacher_id = ?", (teacher_id,), commit=True)

def get_teacher_availability(teacher_id):
    return execute_query("SELECT day_of_week, timeslot_id FROM Teacher_Availability WHERE teacher_id = ?", (teacher_id,), fetch_all=True)

def add_teacher_assignment(teacher_id, class_id, subject_id):
    execute_query("INSERT INTO Teacher_Class_Assignments (teacher_id, class_id, subject_id) VALUES (?, ?, ?)", (teacher_id, class_id, subject_id), commit=True)

def clear_teacher_assignments(teacher_id):
    execute_query("DELETE FROM Teacher_Class_Assignments WHERE teacher_id = ?", (teacher_id,), commit=True)

def get_teacher_assignments(teacher_id):
    return execute_query("SELECT class_id, subject_id FROM Teacher_Class_Assignments WHERE teacher_id = ?", (teacher_id,), fetch_all=True)


# --- Classes ---
def add_class(class_id, class_name, class_teacher_id=None):
    execute_query("INSERT INTO Classes (class_id, class_name, class_teacher_id) VALUES (?, ?, ?)", (class_id, class_name, class_teacher_id), commit=True)

def set_class_teacher(class_id, teacher_id):
    execute_query("UPDATE Classes SET class_teacher_id = ? WHERE class_id = ?", (teacher_id, class_id), commit=True)

def get_all_classes():
    return execute_query("SELECT class_id, class_name FROM Classes ORDER BY class_name", fetch_all=True)

def get_class_by_id(class_id):
    return execute_query("SELECT class_id, class_name FROM Classes WHERE class_id = ?", (class_id,), fetch_one=True)

def delete_class(class_id):
    execute_query("DELETE FROM Classes WHERE class_id = ?", (class_id,), commit=True)

def update_class(class_id, new_name):
    execute_query("UPDATE Classes SET class_name = ? WHERE class_id = ?", (new_name, class_id), commit=True)

def add_linked_subject(class_id, subject_id_1, subject_id_2):
    execute_query("INSERT INTO Linked_Subjects (class_id, subject_id_1, subject_id_2) VALUES (?, ?, ?)", (class_id, subject_id_1, subject_id_2), commit=True)

def clear_linked_subjects(class_id):
    execute_query("DELETE FROM Linked_Subjects WHERE class_id = ?", (class_id,), commit=True)

def get_linked_subjects_for_class(class_id):
    return execute_query("SELECT subject_id_1, subject_id_2 FROM Linked_Subjects WHERE class_id = ?", (class_id,), fetch_all=True)


# --- Timetable generation ---
def clear_timetable():
    execute_query("DELETE FROM Timetable", commit=True)

def get_all_class_assignments():
    return execute_query("SELECT assignment_id, teacher_id, class_id, subject_id FROM Teacher_Class_Assignments", fetch_all=True)

def get_all_teacher_availability():
    return execute_query("SELECT availability_id, teacher_id, day_of_week, timeslot_id FROM Teacher_Availability", fetch_all=True)

def get_class_teachers_with_subject():
    return execute_query("""
    SELECT C.class_id, C.class_teacher_id,
           COALESCE((SELECT subject_id FROM Teacher_Class_Assignments
                     WHERE teacher_id = C.class_teacher_id AND class_id = C.class_id
                     LIMIT 1), 'S_STUDY') AS subject_id
    FROM Classes C
    WHERE C.class_teacher_id IS NOT NULL
    """, fetch_all=True)

def add_timetable_entry(class_id, teacher_id, subject_id, day, timeslot_id):
    return execute_query("INSERT INTO Timetable (class_id, teacher_id, subject_id, day_of_week, timeslot_id) VALUES (?, ?, ?, ?, ?)", (class_id, teacher_id, subject_id, day, timeslot_id), commit=True)

def get_fixed_periods():
    return execute_query("SELECT timeslot_id, fixed_day FROM TimeSlots WHERE is_fixed = 'Yes'", fetch_all=True)


# --- Views (master) ---
def get_timetable_by_class(class_id):
    return execute_query("""
    SELECT T.day_of_week, T.timeslot_id, S.subject_name, Teach.teacher_name
    FROM Timetable T
    JOIN Subjects S ON T.subject_id = S.subject_id
    LEFT JOIN Teachers Teach ON T.teacher_id = Teach.teacher_id
    WHERE T.class_id = ?
    ORDER BY FIELD(T.day_of_week, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), T.timeslot_id
    """, (class_id,), fetch_all=True)

def get_timetable_by_teacher(teacher_id):
    return execute_query("""
    SELECT T.day_of_week, T.timeslot_id, S.subject_name, C.class_name
    FROM Timetable T
    JOIN Subjects S ON T.subject_id = S.subject_id
    JOIN Classes C ON T.class_id = C.class_id
    WHERE T.teacher_id = ?
    ORDER BY FIELD(T.day_of_week, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), T.timeslot_id
    """, (teacher_id,), fetch_all=True)

def get_master_timetable_for_class(class_id):
    return {(d, s): (subj, t or 'N/A') for d, s, subj, t in get_timetable_by_class(class_id)}


# --- Substitution ---
def get_absent_teachers():
    return execute_query("SELECT t.teacher_id, t.teacher_name FROM Absent_Teachers at JOIN Teachers t ON at.teacher_id = t.teacher_id", fetch_all=True)

def add_absent_teacher(teacher_id):
    execute_query("INSERT INTO Absent_Teachers (teacher_id) VALUES (?)", (teacher_id,), commit=True)

def delete_absent_teacher(teacher_id):
    execute_query("DELETE FROM Absent_Teachers WHERE teacher_id = ?", (teacher_id,), commit=True)

def clear_temp_timetable():
    execute_query("DELETE FROM Temp_Timetable", commit=True)

def copy_master_to_temp():
    execute_query("INSERT INTO Temp_Timetable (class_id, teacher_id, subject_id, day_of_week, timeslot_id) SELECT class_id, teacher_id, subject_id, day_of_week, timeslot_id FROM Timetable", commit=True)

def get_jobs_for_teacher_temp(teacher_id, day_of_week):
    return execute_query("SELECT class_id, subject_id, timeslot_id FROM Temp_Timetable WHERE teacher_id = ? AND day_of_week = ?", (teacher_id, day_of_week), fetch_all=True)

def get_other_teachers_for_class(class_id, absent_teacher_id):
    return execute_query("SELECT DISTINCT teacher_id FROM Teacher_Class_Assignments WHERE class_id = ? AND teacher_id != ?", (class_id, absent_teacher_id), fetch_all=True)

def is_teacher_free_temp(teacher_id, day_of_week, timeslot_id):
    if not execute_query("SELECT 1 FROM Teacher_Availability WHERE teacher_id = ? AND day_of_week = ? AND timeslot_id = ?", (teacher_id, day_of_week, timeslot_id), fetch_one=True):
        return False
    return not execute_query("SELECT 1 FROM Temp_Timetable WHERE teacher_id = ? AND day_of_week = ? AND timeslot_id = ?", (teacher_id, day_of_week, timeslot_id), fetch_one=True)

def update_temp_timetable_teacher(class_id, day_of_week, timeslot_id, new_teacher_id):
    execute_query("UPDATE Temp_Timetable SET teacher_id = ? WHERE class_id = ? AND day_of_week = ? AND timeslot_id = ?", (new_teacher_id, class_id, day_of_week, timeslot_id), commit=True)

def get_temp_timetable_for_class(class_id):
    rows = execute_query("""
    SELECT T.day_of_week, T.timeslot_id, S.subject_name, Teach.teacher_name
    FROM Temp_Timetable T
    JOIN Subjects S ON T.subject_id = S.subject_id
    LEFT JOIN Teachers Teach ON T.teacher_id = Teach.teacher_id
    WHERE T.class_id = ?
    ORDER BY FIELD(T.day_of_week, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), T.timeslot_id
    """, (class_id,), fetch_all=True)
    return {(d, s): (subj, t or 'N/A') for d, s, subj, t in rows}

def get_affected_classes_temp():
    return execute_query("""
    SELECT DISTINCT C.class_id, C.class_name
    FROM Classes C
    JOIN Timetable T_master ON C.class_id = T_master.class_id
    JOIN Temp_Timetable T_temp ON T_master.class_id = T_temp.class_id
                             AND T_master.day_of_week = T_temp.day_of_week
                             AND T_master.timeslot_id = T_temp.timeslot_id
    WHERE COALESCE(T_master.teacher_id, 'NULL') != COALESCE(T_temp.teacher_id, 'NULL')
    ORDER BY C.class_name
    """, fetch_all=True)

def get_absent_teacher_report(absent_teacher_id):
    return execute_query("""
    SELECT T_master.day_of_week, T_master.timeslot_id, C.class_name,
           S_master.subject_name AS original_subject,
           T_sub.teacher_name AS substitute_teacher,
           S_sub.subject_name AS substitute_subject
    FROM Timetable T_master
    JOIN Classes C ON T_master.class_id = C.class_id
    JOIN Subjects S_master ON T_master.subject_id = S_master.subject_id
    LEFT JOIN Temp_Timetable T_temp ON T_master.class_id = T_temp.class_id
                                   AND T_master.day_of_week = T_temp.day_of_week
                                   AND T_master.timeslot_id = T_temp.timeslot_id
    LEFT JOIN Teachers T_sub ON T_temp.teacher_id = T_sub.teacher_id
    LEFT JOIN Subjects S_sub ON T_temp.subject_id = S_sub.subject_id
    WHERE T_master.teacher_id = ?
    ORDER BY FIELD(T_master.day_of_week, 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'), T_master.timeslot_id
    """, (absent_teacher_id,), fetch_all=True)
