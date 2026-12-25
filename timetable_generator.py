import db_functions as db 
import random

DAYS_OF_WEEK = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

def add_entry(class_id, teacher_id, subject_id, day, slot_id, occupied_class, occupied_teacher):
    """
    Helper function to book a slot and update our tracking sets.
    Returns True if successful, False if slot is already taken.
    """
    if (class_id, day, slot_id) in occupied_class:
        return False
    if teacher_id and (teacher_id, day, slot_id) in occupied_teacher:
        return False
    
    result = db.add_timetable_entry(class_id, teacher_id, subject_id, day, slot_id)
    
    if result is None:
        print(f"DATABASE ERROR: Failed to add {subject_id} for {class_id} at {day} {slot_id}.")
        return False

    occupied_class.add((class_id, day, slot_id))
    if teacher_id:
        occupied_teacher.add((teacher_id, day, slot_id))
        
    return True

def generate_timetable():
    """
    Main function to generate the entire school timetable.
    """
    print("--- Starting Timetable Generation ---")

    # --- 1. Clear Old Timetable ---
    db.clear_timetable()
    print("Old timetable cleared.")

    # --- 2. Load All Data from DB into Memory ---
    all_classes = db.get_all_classes()
    all_slots = db.get_all_timeslots()
    all_assignments = db.get_all_class_assignments()
    availability_raw = db.get_all_teacher_availability()
    class_teachers = db.get_class_teachers_with_subject()
    fixed_periods = db.get_fixed_periods()
    all_teachers = db.get_all_teachers() or []
    
    study_subject_id = 'S_STUDY'
    proxy_subject_id = 'S_PROXY'

    availability_set = set((t_id, day, s_id) for _, t_id, day, s_id in availability_raw)
    occupied_class_slots = set()
    occupied_teacher_slots = set()

    # --- 3. PRE-SCHEDULING (Handling your special rules) ---
    print("Scheduling fixed periods...")
    cca_subject_id = 'S_CCA' 
    
    if fixed_periods:
        for class_info in all_classes:
            class_id = class_info[0]
            for (slot_id, day) in fixed_periods:
                if day == 'None': continue
                add_entry(class_id, None, cca_subject_id, day, slot_id, occupied_class_slots, occupied_teacher_slots)

    print("Scheduling class teacher periods...")
    try:
        first_slot_id = all_slots[0][0]
    except IndexError:
        print("ERROR: No time slots found in database. Aborting.")
        return

    fixed_period_lookup = set((day, slot_id) for (slot_id, day) in fixed_periods)

    for class_id, teacher_id, subject_id in class_teachers:
        if not subject_id:
            print(f"Warning: Class teacher {teacher_id} has no subject assigned to class {class_id}. Skipping.")
            continue
            
        for day in DAYS_OF_WEEK:
            if (day, first_slot_id) in fixed_period_lookup:
                continue # Don't overwrite fixed periods
            
            if (teacher_id, day, first_slot_id) in occupied_teacher_slots:
                print(f"CRITICAL ERROR: Class teacher {teacher_id} is already booked at {day}, {first_slot_id} but is also class teacher for {class_id}.")
                continue
            
            # Force the entry
            add_entry(class_id, 
                      teacher_id, 
                      subject_id, 
                      day, 
                      first_slot_id, 
                      occupied_class_slots, 
                      occupied_teacher_slots)

    # --- 4. Create a quick lookup for class subjects ---
    class_subjects_map = {}
    for _, teacher_id, class_id, subject_id in all_assignments:
        if subject_id in ['S_CCA', 'S_STUDY', 'S_PROXY']: continue
        if class_id not in class_subjects_map:
            class_subjects_map[class_id] = []
        class_subjects_map[class_id].append((subject_id, teacher_id))

    # --- 5. "SLOT-CENTRIC" MAIN SCHEDULING ---
    print("Scheduling all other subjects (slot-centric)...")
    
    for (class_id, _) in all_classes:
        subjects_to_try = class_subjects_map.get(class_id, [])
        
        for day in DAYS_OF_WEEK:
            for (slot_id, _, _, _, _) in all_slots:
                
                # Check if this slot is already occupied
                if (class_id, day, slot_id) in occupied_class_slots:
                    continue
                
                random.shuffle(subjects_to_try)
                slot_filled = False
                
                # --- ATTEMPT 1: Find the IDEAL teacher/subject ---
                for (subject_id, teacher_id) in subjects_to_try:
                    is_available = (teacher_id, day, slot_id) in availability_set
                    is_free = (teacher_id, day, slot_id) not in occupied_teacher_slots
                    
                    if is_available and is_free:
                        add_entry(class_id, teacher_id, subject_id, day, slot_id, 
                                  occupied_class_slots, occupied_teacher_slots)
                        slot_filled = True
                        break 
                
                if slot_filled:
                    continue 
                
                # --- ATTEMPT 2: Find ANY free teacher (PROXY) ---
                random.shuffle(all_teachers)
                for (teacher_id, _) in all_teachers:
                    is_available = (teacher_id, day, slot_id) in availability_set
                    is_free = (teacher_id, day, slot_id) not in occupied_teacher_slots
                    
                    if is_available and is_free:
                        add_entry(class_id, teacher_id, proxy_subject_id, day, slot_id, 
                                  occupied_class_slots, occupied_teacher_slots)
                        slot_filled = True
                        break

                if slot_filled:
                    continue

                # --- ATTEMPT 3: Last resort (STUDY PERIOD) ---
                add_entry(class_id, None, study_subject_id, day, slot_id, 
                          occupied_class_slots, occupied_teacher_slots)
    
    print("--- Timetable Generation Complete! ---")