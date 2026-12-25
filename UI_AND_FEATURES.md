# Timetable Generator — UI & Features (v2.0)

A desktop GUI (Tkinter) for managing a school timetable. This document describes what the user sees and does on each screen.

## Overview

- Single window app, default size **600 × 750**.
- Pages are stacked and swapped in place (no separate windows); a `← Back` button sits top-left on sub-pages.
- Long pages scroll (mouse wheel supported on Windows, and Linux button 4/5).
- Data lives in MariaDB; the app connects to the local `school_timetable` database.

## Visual Style

A clean black-and-white theme:

- White background, black text; Arial fonts.
- **Primary buttons** – black background, white text.
- **Secondary buttons** (e.g. export, temp-timetable views) – white background, black border/text.
- **Availability grid** – cells are white when OFF, filled black when ON (click to toggle).
- **Timetable grid** – light-grey headers; plain cells otherwise. Special cells (`CCA`, `Proxy`) render black with white text. In the substituted-class view, cells that changed from the master are highlighted **light yellow**.
- Icons are emoji (📅 ⚙️ 🗓️) used as page headers.

## Navigation Map

```
Home
├─ 1. Update Details
│   ├─ Manage Teachers
│   │   ├─ Add New Teacher
│   │   └─ Edit Teacher
│   ├─ Manage Classes
│   │   ├─ Add New Class
│   │   └─ Edit Class
│   └─ Manage Class Timings
│       ├─ Add New Period
│       └─ Edit Period
├─ 2. Generate Master Timetable   (action, no page)
├─ 3. View Timetables
│   └─ View Timetable (display: by class / by teacher / substituted)
└─ 4. Manage Substitutions
```

## Screens

### Home
- Title "Timetable Management" with subtitle.
- Four buttons: **1. Update Details**, **2. Generate Master Timetable**, **3. View Timetables**, **4. Manage Substitutions**.
- *Generate* runs the scheduler immediately (shows a confirm prompt, then a success/error dialog).

### Update Details (menu)
- Entry point to the three configuration areas: **Manage Teachers**, **Manage Classes**, **Manage Class Timings**.

### Manage Teachers (list)
- **Add New Teacher** button.
- One row per teacher with **Edit** and **Delete** (delete asks for confirmation).
- Shows "No teachers found. Add one!" when empty.

### Add / Edit Teacher (form)
- **Teacher ID** (Add only; Edit shows it read-only) and **Teacher Name**.
- **Is Class Teacher?** checkbox + class dropdown.
- **Subject Assignments**: pick a Class + Subject, press **+ Add** to attach. Typing a new subject name prompts to create it on the fly (subject id is derived from the name).
- **Weekly Availability**: grid of days (Mon–Sat) × periods; click a cell to toggle available/unavailable. **Apply Monday to All** copies Monday's row to the rest of the week.
- **Save / Update Teacher**.
- Edit pre-fills the teacher's name, class-teacher role, assignments and availability.

### Manage Classes (list)
- **Add New Class** button; per-row **Edit** / **Delete** (with confirmation).

### Add / Edit Class (form)
- **Class ID** (Add only; Edit read-only) and **Class Name**.
- **Linked Subjects (Electives)**: choose two subjects and **+ Add Link** to pair them (e.g. electives that must not clash). Self-linking is rejected.
- **Save / Update Class**.

### Manage Class Timings (list)
- **Add New Period** button; per-row **Edit** / **Delete** (with confirmation).
- Columns: Period ID, Time (start–end), Fixed (Yes (day) / No).

### Add / Edit Period (form)
- **Period ID**, **Start Time**, **End Time** (`HH:MM`).
- **Is this a fixed period?** (e.g. CCA) checkbox. If yes, choose the **day** it applies to. A fixed period requires a day.
- **Save / Update Period**.

### Manage Substitutions
- **Add Teacher to Absent List**: teacher dropdown + **+ Add**.
- **Generate Temporary Substitution Timetable** button.
- **Current Absent List** with a **Delete** per entry.

### View Timetables (menu)
- **View Master Timetable (by Class)**
- **View Master Timetable (by Teacher)**
- **View Substituted Timetable (by Class)**
- **View Substituted Timetable (by Teacher)** — shows a substitution report for an absent teacher.

### View Timetable (display)
- A dropdown to pick the Class, Teacher, affected Class, or Absent Teacher (depending on mode).
- **Export to CSV** button (top-right).
- The timetable **grid**: rows = days (Mon–Sat), columns = periods. Each cell shows the **subject** on the first line and the **teacher** (or class, in teacher view) on the second. Empty cells are blank.
- In the substituted-class view, only classes with at least one substitution are listed, and changed cells are highlighted yellow.
- In the substituted-teacher (report) view, each cell shows the original subject/class and the covering teacher (`Cover: …`).

## Core Features

### Master Timetable Generation
Heuristic scheduler (`timetable_generator.py`). For every class it:
1. Clears the old timetable.
2. Books **fixed periods** (e.g. CCA) on their fixed day for all classes.
3. Gives each **class teacher** a period with their own class in the first period of each day.
4. Fills remaining slots per class/day/period:
   - first with an **assigned subject teacher** who is available and free,
   - else any **free available teacher** (recorded as a `Proxy` period),
   - else a **Study Period**.

Teacher and class slot occupancy is tracked to avoid double-booking. Results vary run-to-run (randomised).

### Substitutions
For each absent teacher (`substitution.py`):
1. Copies the master timetable into a temporary one.
2. For the absent teacher's slots, prefers another teacher already assigned to that class, else any free teacher (proxy), else a Study Period.

### Availability Editor
Per teacher, toggle availability across all day/period combos; bulk-fill from Monday. Used by both the generator and substitutions.

### CSV Export
Exports the currently shown grid (any mode) to a `.csv` file: first column is Day, then one column per period. Multi-line cell text is flattened to single lines.

### Live Data
All screens reload current data when opened (teachers, classes, periods, timetables), so edits appear immediately after saving.
