import os
import mariadb

# --- CONFIGURATION ---
DB_CONFIG = {
    'host': os.environ.get('TTGEN_DB_HOST', 'localhost'),
    'user': os.environ.get('TTGEN_DB_USER', 'root'),
    'password': os.environ.get('TTGEN_DB_PASSWORD', '')
}
DB_NAME = os.environ.get('TTGEN_DB_NAME', 'school_timetable')
# ---------------------

TABLES = {}

TABLES['Subjects'] = (
    "CREATE TABLE IF NOT EXISTS `Subjects` ("
    "  `subject_id` VARCHAR(10) NOT NULL,"
    "  `subject_name` VARCHAR(100) NOT NULL,"
    "  PRIMARY KEY (`subject_id`)"
    ") ENGINE=InnoDB")

TABLES['TimeSlots'] = (
    "CREATE TABLE IF NOT EXISTS `TimeSlots` ("
    "  `timeslot_id` VARCHAR(10) NOT NULL,"
    "  `start_time` TIME NOT NULL,"
    "  `end_time` TIME NOT NULL,"
    "  `is_fixed` ENUM('No', 'Yes') NOT NULL DEFAULT 'No',"
    "  `fixed_day` ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'None') NOT NULL DEFAULT 'None',"
    "  PRIMARY KEY (`timeslot_id`)"
    ") ENGINE=InnoDB")

TABLES['Teachers'] = (
    "CREATE TABLE IF NOT EXISTS `Teachers` ("
    "  `teacher_id` VARCHAR(10) NOT NULL,"
    "  `teacher_name` VARCHAR(100) NOT NULL,"
    "  PRIMARY KEY (`teacher_id`)"
    ") ENGINE=InnoDB")

TABLES['Classes'] = (
    "CREATE TABLE IF NOT EXISTS `Classes` ("
    "  `class_id` VARCHAR(10) NOT NULL,"
    "  `class_name` VARCHAR(100) NOT NULL,"
    "  `class_teacher_id` VARCHAR(10) DEFAULT NULL,"
    "  PRIMARY KEY (`class_id`),"
    "  CONSTRAINT `fk_class_teacher` FOREIGN KEY (`class_teacher_id`) "
    "     REFERENCES `Teachers` (`teacher_id`) ON DELETE SET NULL"
    ") ENGINE=InnoDB")

TABLES['Teacher_Availability'] = (
    "CREATE TABLE IF NOT EXISTS `Teacher_Availability` ("
    "  `availability_id` INT AUTO_INCREMENT NOT NULL,"
    "  `teacher_id` VARCHAR(10) NOT NULL,"
    "  `day_of_week` ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday') NOT NULL,"
    "  `timeslot_id` VARCHAR(10) NOT NULL,"
    "  PRIMARY KEY (`availability_id`),"
    "  UNIQUE KEY `uq_teacher_day_slot` (`teacher_id`, `day_of_week`, `timeslot_id`),"
    "  CONSTRAINT `fk_avail_teacher` FOREIGN KEY (`teacher_id`) "
    "     REFERENCES `Teachers` (`teacher_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_avail_timeslot` FOREIGN KEY (`timeslot_id`) "
    "     REFERENCES `TimeSlots` (`timeslot_id`) ON DELETE CASCADE"
    ") ENGINE=InnoDB")

TABLES['Teacher_Class_Assignments'] = (
    "CREATE TABLE IF NOT EXISTS `Teacher_Class_Assignments` ("
    "  `assignment_id` INT AUTO_INCREMENT NOT NULL,"
    "  `teacher_id` VARCHAR(10) NOT NULL,"
    "  `class_id` VARCHAR(10) NOT NULL,"
    "  `subject_id` VARCHAR(10) NOT NULL,"
    "  PRIMARY KEY (`assignment_id`),"
    "  CONSTRAINT `fk_assign_teacher` FOREIGN KEY (`teacher_id`) "
    "     REFERENCES `Teachers` (`teacher_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_assign_class` FOREIGN KEY (`class_id`) "
    "     REFERENCES `Classes` (`class_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_assign_subject` FOREIGN KEY (`subject_id`) "
    "     REFERENCES `Subjects` (`subject_id`) ON DELETE CASCADE"
    ") ENGINE=InnoDB")

TABLES['Linked_Subjects'] = (
    "CREATE TABLE IF NOT EXISTS `Linked_Subjects` ("
    "  `link_id` INT AUTO_INCREMENT NOT NULL,"
    "  `class_id` VARCHAR(10) NOT NULL,"
    "  `subject_id_1` VARCHAR(10) NOT NULL,"
    "  `subject_id_2` VARCHAR(10) NOT NULL,"
    "  PRIMARY KEY (`link_id`),"
    "  CONSTRAINT `fk_link_class` FOREIGN KEY (`class_id`) "
    "     REFERENCES `Classes` (`class_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_link_sub1` FOREIGN KEY (`subject_id_1`) "
    "     REFERENCES `Subjects` (`subject_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_link_sub2` FOREIGN KEY (`subject_id_2`) "
    "     REFERENCES `Subjects` (`subject_id`) ON DELETE CASCADE"
    ") ENGINE=InnoDB")

TABLES['Timetable'] = (
    "CREATE TABLE IF NOT EXISTS `Timetable` ("
    "  `timetable_id` INT AUTO_INCREMENT NOT NULL,"
    "  `class_id` VARCHAR(10) NOT NULL,"
    "  `teacher_id` VARCHAR(10) DEFAULT NULL,"
    "  `subject_id` VARCHAR(10) NOT NULL,"
    "  `day_of_week` ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday') NOT NULL,"
    "  `timeslot_id` VARCHAR(10) NOT NULL,"
    "  PRIMARY KEY (`timetable_id`),"
    "  UNIQUE KEY `uq_class_day_slot` (`class_id`, `day_of_week`, `timeslot_id`),"
    "  UNIQUE KEY `uq_teacher_day_slot` (`teacher_id`, `day_of_week`, `timeslot_id`),"
    "  CONSTRAINT `fk_tt_class` FOREIGN KEY (`class_id`) "
    "     REFERENCES `Classes` (`class_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_tt_teacher` FOREIGN KEY (`teacher_id`) "
    "     REFERENCES `Teachers` (`teacher_id`) ON DELETE SET NULL,"
    "  CONSTRAINT `fk_tt_subject` FOREIGN KEY (`subject_id`) "
    "     REFERENCES `Subjects` (`subject_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_tt_timeslot` FOREIGN KEY (`timeslot_id`) "
    "     REFERENCES `TimeSlots` (`timeslot_id`) ON DELETE CASCADE"
    ") ENGINE=InnoDB")

# --- NEW TABLE 1 ---
TABLES['Absent_Teachers'] = (
    "CREATE TABLE IF NOT EXISTS `Absent_Teachers` ("
    "  `absent_id` INT AUTO_INCREMENT NOT NULL,"
    "  `teacher_id` VARCHAR(10) NOT NULL,"
    "  PRIMARY KEY (`absent_id`),"
    "  UNIQUE KEY `uq_teacher` (`teacher_id`),"
    "  CONSTRAINT `fk_absent_teacher` FOREIGN KEY (`teacher_id`) "
    "     REFERENCES `Teachers` (`teacher_id`) ON DELETE CASCADE"
    ") ENGINE=InnoDB")

# --- NEW TABLE 2 ---
TABLES['Temp_Timetable'] = (
    "CREATE TABLE IF NOT EXISTS `Temp_Timetable` ("
    "  `timetable_id` INT AUTO_INCREMENT NOT NULL,"
    "  `class_id` VARCHAR(10) NOT NULL,"
    "  `teacher_id` VARCHAR(10) DEFAULT NULL,"
    "  `subject_id` VARCHAR(10) NOT NULL,"
    "  `day_of_week` ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday') NOT NULL,"
    "  `timeslot_id` VARCHAR(10) NOT NULL,"
    "  PRIMARY KEY (`timetable_id`),"
    "  UNIQUE KEY `uq_temp_class_day_slot` (`class_id`, `day_of_week`, `timeslot_id`),"
    "  UNIQUE KEY `uq_temp_teacher_day_slot` (`teacher_id`, `day_of_week`, `timeslot_id`),"
    "  CONSTRAINT `fk_temp_tt_class` FOREIGN KEY (`class_id`) "
    "     REFERENCES `Classes` (`class_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_temp_tt_teacher` FOREIGN KEY (`teacher_id`) "
    "     REFERENCES `Teachers` (`teacher_id`) ON DELETE SET NULL,"
    "  CONSTRAINT `fk_temp_tt_subject` FOREIGN KEY (`subject_id`) "
    "     REFERENCES `Subjects` (`subject_id`) ON DELETE CASCADE,"
    "  CONSTRAINT `fk_temp_tt_timeslot` FOREIGN KEY (`timeslot_id`) "
    "     REFERENCES `TimeSlots` (`timeslot_id`) ON DELETE CASCADE"
    ") ENGINE=InnoDB")

def create_database(cursor):
    try:
        cursor.execute(f"CREATE DATABASE {DB_NAME} DEFAULT CHARACTER SET 'utf8'")
        print(f"Database '{DB_NAME}' created successfully.")
    except mariadb.Error as err:
        print(f"Failed to create database: {err}")
        exit(1)

def main():
    conn = None
    cursor = None
    try:
        conn = mariadb.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
        print(f"Database '{DB_NAME}' dropped (if existed).")
        create_database(cursor)
        cursor.execute(f"USE {DB_NAME}")
        
        for table_name in TABLES:
            table_description = TABLES[table_name]
            try:
                print(f"Creating table '{table_name}': ", end='')
                cursor.execute(table_description)
                print("OK")
            except mariadb.Error as err:
                print(err)
        
        print(f"\nSuccessfully created database '{DB_NAME}' and all tables.")

    except mariadb.Error as err:
        print(f"Error: {err}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == "__main__":
    main()