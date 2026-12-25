# ttgen-desktop: Timetable Generator (v1)

**The original desktop app. Used at my school since 2025.** The web version, with sharing and PDF export, is [ttgen](https://github.com/ozain612/ttgen) ([live](https://ttgen-delta.vercel.app)).

![Master timetable](screenshots/timetable-preview.png)

- **Generates the master timetable:** fixed periods first, class teachers in the first period of each day, then the assigned subject teacher, then any free teacher, then a study period.
- **Substitutions:** mark teachers absent and it builds a temporary timetable, highlighting every change.
- **Views by class and by teacher**, with CSV export.
- Manage teachers, classes and class timings, including a weekly availability grid.

## Screens
- **Home:** four options: Update Details, Generate Master Timetable, View Timetables and Manage Substitutions. (home.png)

![Home](screenshots/home.png)

- **Update Details:** Manage Teachers, Manage Classes and Manage Class Timings. (update-details.png)

![Update Details](screenshots/update-details.png)

- **Manage Teachers:** the list of teachers, with add, edit and delete. (manage-teachers.png)

![Manage Teachers](screenshots/manage-teachers.png)

- **Manage Class Timings:** period slots P1 to P8 and FP1 to FP2, their times and the fixed-period settings. (manage-timings.png)

![Manage Class Timings](screenshots/manage-timings.png)

- **View Timetables:** the weekly master timetable by class, with CSV export. (timetable-preview.png)

![View Timetables](screenshots/timetable-preview.png)

Python · Tkinter · MariaDB

## Run it

Requires Python 3.13 (Tkinter is included with Python) and a running MariaDB server.

1. Install the Python dependency:

   ```powershell
   python -m pip install -r requirements.txt
   ```

   The only third-party package imported by the code is `mariadb` (`mariadb-connector-python`).

2. Set the database credentials with environment variables (copy `.env.example` for the variable names). All four values are read by `db_functions.py`, `clear.py`, `start_db.bat` and `stop_db.bat`:

   | Variable | Default |
   |----------|---------|
   | `TTGEN_DB_HOST` | `localhost` |
   | `TTGEN_DB_USER` | `root` |
   | `TTGEN_DB_PASSWORD` | empty |
   | `TTGEN_DB_NAME` | `school_timetable` |

   In PowerShell:

   ```powershell
   $env:TTGEN_DB_HOST = "localhost"
   $env:TTGEN_DB_USER = "root"
   $env:TTGEN_DB_PASSWORD = "your-mariadb-password"
   ```

   In Command Prompt, use `set TTGEN_DB_PASSWORD=your-mariadb-password`.

3. Create the database and tables. There is no separate `schema.sql`: `clear.py` creates its own database and all 10 tables (`Subjects`, `TimeSlots`, `Teachers`, `Classes`, `Teacher_Availability`, `Teacher_Class_Assignments`, `Linked_Subjects`, `Timetable`, `Absent_Teachers`, `Temp_Timetable`) from the `TABLES` dictionary in `clear.py`:

   ```powershell
   python clear.py
   ```

   **Warning:** `clear.py` runs `DROP DATABASE IF EXISTS school_timetable` first, so it deletes any existing data in that database.

4. Start the app:

   ```powershell
   python app.py
   ```

Optional: `python add.py` clears all tables, seeds synthetic demo teachers, classes, subjects and period slots, and runs the master-timetable generator.

`start_db.bat`, `stop_db.bat` and `installer.bat` target the original portable MariaDB layout (`../db-server` with data in `../db-data`, not included here); `installer.bat` checks dependencies, starts that server and runs `clear.py`.

## License
MIT

*Solo project by Omar Zain Hassan.*
