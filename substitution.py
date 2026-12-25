import db_functions as db
import random

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

def run_full_substitution():
    """
    Wipes the Temp_Timetable, copies the master, and then substitutes
    for all teachers in the Absent_Teachers list.
    """
    print("--- Running Full Substitution ---")
    
    # 1. Get the list of absent teachers
    absent_teachers = db.get_absent_teachers() or [] # <--- FIX 1
    if not absent_teachers:
        print("No absent teachers found. Clearing temp table.")
        db.clear_temp_timetable()
        return "No absent teachers selected. Temporary timetable is empty."
        
    absent_teacher_ids = [t[0] for t in absent_teachers]
    print(f"Absent teachers: {absent_teacher_ids}")

    # 2. Reset and copy the master timetable
    db.clear_temp_timetable()
    db.copy_master_to_temp()
    print("Copied master timetable to temp table.")

    # 3. Get all available teachers for fallback
    all_teachers = db.get_all_teachers() or [] # <--- FIX 2
    proxy_subject_id = 'S_PROXY'
    study_subject_id = 'S_STUDY'
    
    # 4. Loop through every absent teacher for the whole week
    for absent_teacher_id in absent_teacher_ids:
        for day in DAYS:
            # Find all jobs for this teacher on this day from the TEMP table
            jobs = db.get_jobs_for_teacher_temp(absent_teacher_id, day) or [] # <--- FIX 3
            
            for (class_id, subject_id, timeslot_id) in jobs:
                found_sub = False
                
                # Priority 1: Find ideal teacher
                ideal_teachers = db.get_other_teachers_for_class(class_id, absent_teacher_id) or [] # <-- Bonus Fix
                random.shuffle(ideal_teachers)
                
                for (ideal_teacher_id,) in ideal_teachers:
                    if db.is_teacher_free_temp(ideal_teacher_id, day, timeslot_id):
                        db.update_temp_timetable_teacher(class_id, day, timeslot_id, ideal_teacher_id)
                        found_sub = True
                        break
                
                if found_sub: continue

                # Priority 2: Find any free teacher (Proxy)
                random.shuffle(all_teachers)
                for (fallback_teacher_id, _) in all_teachers:
                    if fallback_teacher_id in absent_teacher_ids: continue
                    
                    if db.is_teacher_free_temp(fallback_teacher_id, day, timeslot_id):
                        db.update_temp_timetable_teacher(class_id, day, timeslot_id, fallback_teacher_id)
                        db.execute_query(
                            "UPDATE Temp_Timetable SET subject_id = ? WHERE class_id = ? AND day_of_week = ? AND timeslot_id = ?",
                            (proxy_subject_id, class_id, day, timeslot_id), commit=True
                        )
                        found_sub = True
                        break

                if found_sub: continue

                # Priority 3: Last resort (Study Period)
                db.update_temp_timetable_teacher(class_id, day, timeslot_id, None) # No teacher
                db.execute_query(
                    "UPDATE Temp_Timetable SET subject_id = ? WHERE class_id = ? AND day_of_week = ? AND timeslot_id = ?",
                    (study_subject_id, class_id, day, timeslot_id), commit=True
                )
                
    print("--- Substitution Run Complete ---")
    return f"Temporary timetable generated for {len(absent_teacher_ids)} absent teachers."