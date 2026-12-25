import db_functions as db
import timetable_generator as generator
import random

FIRST_NAMES = ['Aarav', 'Vivaan', 'Aditya', 'Vihaan', 'Arjun', 'Sai', 'Reyansh', 'Ayaan', 'Krishna', 'Ishaan',
               'Saanvi', 'Aadhya', 'Kiara', 'Diya', 'Pari', 'Ananya', 'Riya', 'Aarohi', 'Priya', 'Isha']
LAST_NAMES = ['Sharma', 'Verma', 'Gupta', 'Singh', 'Patel', 'Kumar', 'Reddy', 'Yadav', 'Murthy', 'Chen',
              'Rao', 'Iyer', 'Nair', 'Menon', 'Joshi', 'Deshpande', 'Roy', 'Das', 'Khan', 'Begum']
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']


def clear_data():
    print("--- 1. CLEARING OLD DATA ---")
    for t in ["Timetable", "Temp_Timetable", "Absent_Teachers", "Teacher_Class_Assignments",
              "Teacher_Availability", "Linked_Subjects", "Classes", "Teachers", "TimeSlots", "Subjects"]:
        if db.execute_query(f"DELETE FROM {t}", commit=True) is None:
            print(f"Error clearing {t}")
            return False
    print("All tables cleared successfully.")
    return True


def populate_subjects():
    print("Populating Subjects...")
    subjects = [
        ('S_MATH', 'Mathematics'), ('S_PHY', 'Physics'), ('S_CHEM', 'Chemistry'),
        ('S_BIO', 'Biology'), ('S_ENG', 'English'), ('S_HIST', 'History'),
        ('S_GEO', 'Geography'), ('S_HIN', 'Hindi'), ('S_CS', 'Computer Science'),
        ('S_PE', 'Physical Education'),
        ('S_CCA', 'CCA'), ('S_PROXY', 'Substitution Period'), ('S_STUDY', 'Study Period')
    ]
    db.execute_many("INSERT INTO Subjects (subject_id, subject_name) VALUES (?, ?)", subjects)
    return subjects


def populate_periods():
    print("Populating TimeSlots (Periods)...")
    periods = [
        ('P1', '08:30', '09:10', 'No', 'None'), ('P2', '09:10', '09:50', 'No', 'None'),
        ('P3', '09:50', '10:30', 'No', 'None'), ('P4', '10:30', '11:10', 'No', 'None'),
        ('P5', '11:30', '12:10', 'No', 'None'), ('P6', '12:10', '12:50', 'No', 'None'),
        ('P7', '13:30', '14:10', 'No', 'None'), ('P8', '14:10', '14:50', 'No', 'None'),
        ('FP1', '14:50', '15:30', 'Yes', 'Saturday'),
        ('FP2', '15:30', '16:10', 'Yes', 'Saturday')
    ]
    db.execute_many("INSERT INTO TimeSlots (timeslot_id, start_time, end_time, is_fixed, fixed_day) VALUES (?, ?, ?, ?, ?)", periods)
    return [p[0] for p in periods]


def populate_teachers_classes_and_assignments(subjects):
    print("Populating Teachers, Classes, and Assignments...")
    teacher_specialties = {
        'S_MATH': 10, 'S_PHY': 8, 'S_CHEM': 8, 'S_BIO': 8, 'S_ENG': 10,
        'S_HIST': 7, 'S_GEO': 7, 'S_HIN': 10, 'S_CS': 8, 'S_PE': 6
    }
    teacher_rows, teacher_map, all_teacher_ids = [], {}, []
    for subject_id, count in teacher_specialties.items():
        teacher_map[subject_id] = []
        for i in range(count):
            teacher_id = f"T_{subject_id[2:]}_{i+1}"
            teacher_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)} ({subject_id[2:]})"
            teacher_rows.append((teacher_id, teacher_name))
            teacher_map[subject_id].append(teacher_id)
            all_teacher_ids.append(teacher_id)
    for i in range(5):
        teacher_id = f"T_SUB_{i+1}"
        teacher_rows.append((teacher_id, f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)} (Substitute)"))
        all_teacher_ids.append(teacher_id)
    db.execute_many("INSERT INTO Teachers (teacher_id, teacher_name) VALUES (?, ?)", teacher_rows)
    print(f"Created {len(all_teacher_ids)} teachers.")

    classes = [(f"C{g}{s}", f"Grade {g}{s}") for g in ['6', '7', '8', '9', '10', '11', '12'] for s in ['A', 'B', 'C', 'D']]
    core_subjects = [s[0] for s in subjects if s[0] not in ['S_CCA', 'S_PROXY', 'S_STUDY']]
    class_rows, assign_rows, teacher_index = [], [], 0
    for (class_id, class_name) in classes:
        class_teacher_id = all_teacher_ids[teacher_index % len(all_teacher_ids)]
        class_rows.append((class_id, class_name, class_teacher_id))
        teacher_index += 1
        for subject_id in core_subjects:
            teacher_list = teacher_map.get(subject_id, all_teacher_ids)
            assign_rows.append((teacher_list[teacher_index % len(teacher_list)], class_id, subject_id))
    db.execute_many("INSERT INTO Classes (class_id, class_name, class_teacher_id) VALUES (?, ?, ?)", class_rows)
    db.execute_many("INSERT INTO Teacher_Class_Assignments (teacher_id, class_id, subject_id) VALUES (?, ?, ?)", assign_rows)
    print(f"Created {len(classes)} classes and {len(assign_rows)} assignments.")
    return all_teacher_ids


def populate_availability(all_teacher_ids, all_period_ids):
    rows = [(t, d, s) for t in all_teacher_ids for d in DAYS for s in all_period_ids]
    print(f"Populating Teacher Availability ({len(rows)} records)...")
    db.execute_many("INSERT INTO Teacher_Availability (teacher_id, day_of_week, timeslot_id) VALUES (?, ?, ?)", rows)
    print(f"Created {len(rows)} availability records.")


def main():
    if not clear_data():
        print("Halting population due to error in clearing database.")
        return
    subjects = populate_subjects()
    all_period_ids = populate_periods()
    all_teacher_ids = populate_teachers_classes_and_assignments(subjects)
    populate_availability(all_teacher_ids, all_period_ids)
    print("\n--- 3. RUNNING TIMETABLE GENERATOR ---")
    generator.generate_timetable()
    print("\n--- 4. FETCHING AND DISPLAYING SAMPLE RESULT ---")
    timetable_sample = db.get_timetable_by_class('C6A')
    if timetable_sample:
        print("Generated Timetable for Grade 6A:")
        print("Day\t\tSlot\tSubject\t\tTeacher")
        print("-" * 60)
        for row in timetable_sample:
            day, slot, subject, teacher = row
            print(f"{day:<10}\t{slot:<5}\t{subject:<15}\t{teacher if teacher else 'N/A'}")
    else:
        print("No timetable data found for Grade 6A.")

if __name__ == "__main__":
    main()


def main():
    if not clear_data():
        print("Halting population due to error in clearing database.")
        return
        
    subjects = populate_subjects()
    all_period_ids = populate_periods()
    all_teacher_ids = populate_teachers_classes_and_assignments(subjects)
    populate_availability(all_teacher_ids, all_period_ids)
    
    print("\n--- 3. RUNNING TIMETABLE GENERATOR ---")
    generator.generate_timetable()
    
    print("\n--- 4. FETCHING AND DISPLAYING SAMPLE RESULT ---")
    timetable_sample = db.get_timetable_by_class('C6A') # Get Grade 6A
    
    if timetable_sample:
        print("Generated Timetable for Grade 6A:")
        print("Day\t\tSlot\tSubject\t\tTeacher")
        print("-" * 60)
        for row in timetable_sample:
            day, slot, subject, teacher = row
            teacher_name = teacher if teacher else 'N/A'
            print(f"{day:<10}\t{slot:<5}\t{subject:<15}\t{teacher_name}")
    else:
        print("No timetable data found for Grade 6A.")

if __name__ == "__main__":
    main()