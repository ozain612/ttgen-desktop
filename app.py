import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog
import db_functions as db
import substitution as sub
import timetable_generator as gen
import csv

# --- Define Our Colors & Fonts ---
COLOR_BG = "#FFFFFF"
COLOR_FG = "#000000"
COLOR_BTN_BG = "#000000"
COLOR_BTN_FG = "#FFFFFF"
COLOR_BTN_SEC_BG = "#FFFFFF"
COLOR_BTN_SEC_FG = "#000000"
COLOR_AVAIL_ON_BG = "#000000"
COLOR_AVAIL_ON_FG = "#FFFFFF"
COLOR_AVAIL_OFF_BG = "#FFFFFF"
COLOR_AVAIL_OFF_FG = "#000000"
COLOR_SPECIAL_BG = "#000000"
COLOR_SPECIAL_FG = "#FFFFFF"
COLOR_GRID_HEADER = "#EEEEEE"
COLOR_HIGHLIGHT = "#FFFFE0" # Light yellow for highlights

FONT_TITLE = ("Arial", 18, "bold")
FONT_SUBTITLE = ("Arial", 12)
FONT_BUTTON = ("Arial", 14)
FONT_LABEL = ("Arial", 12)
FONT_BACK = ("Arial", 10, "bold")
FONT_GRID = ("Arial", 10)
FONT_GRID_HEADER = ("Arial", 10, "bold")

# --- HELPER FUNCTION FOR THE TIMEDELTA BUG ---
def format_timedelta_to_time(td):
    if td is None: return "00:00"
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    return f"{hours:02}:{minutes:02}"

# --- HELPER FUNCTION FOR SCROLLING ---
def bind_mousewheel(widget, canvas):
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    def _on_linux_scroll(event):
        if event.num == 4: canvas.yview_scroll(-1, "units")
        elif event.num == 5: canvas.yview_scroll(1, "units")
    
    widget.bind("<MouseWheel>", _on_mousewheel)
    widget.bind("<Button-4>", _on_linux_scroll)
    widget.bind("<Button-5>", _on_linux_scroll)
    for child in widget.winfo_children():
        bind_mousewheel(child, canvas)

# --- HELPER CLASS FOR SCROLLABLE FRAMES ---
class ScrollableFrame(tk.Frame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.config(bg=COLOR_BG)
        self.canvas = tk.Canvas(self, bg=COLOR_BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_content_frame = tk.Frame(self.canvas, bg=COLOR_BG)
        self.scrollable_content_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_window_id = self.canvas.create_window((0, 0), window=self.scrollable_content_frame, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_window_id, width=e.width))
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        bind_mousewheel(self, self.canvas)
    def get_content_frame(self):
        return self.scrollable_content_frame


class TimetableApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Timetable Management")
        self.geometry("600x750")
        
        container = tk.Frame(self, bg=COLOR_BG)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        all_pages = (
            HomePage, UpdateDetailsPage, ManageTeachersPage, AddTeacherPage, EditTeacherPage,
            ManageClassesPage, AddClassPage, EditClassPage,
            ManageTimingsPage, AddTimingPage, EditTimingPage,
            SubstitutePage, ViewTimetableMenuPage, ViewTimetableDisplayPage
        )
        
        for PageClass in all_pages:
            page = PageClass(container, self)
            self.frames[PageClass] = page
            page.grid(row=0, column=0, sticky="nsew")

        self.show_frame(HomePage)

    def show_frame(self, page_class):
        frame = self.frames[page_class]
        if hasattr(frame, 'refresh_data'):
            frame.refresh_data()
        frame.tkraise()
        
    def run_generator(self):
        try:
            messagebox.showinfo("Generator", "Starting... Click OK to begin.")
            gen.generate_timetable() 
            messagebox.showinfo("Success", "Timetable generated successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Timetable generation failed: {e}")

# -----------------------------------------------------------------
# --- PAGE 1: HOME (MAIN MENU) ---
# -----------------------------------------------------------------
class HomePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        
        icon_label = tk.Label(self, text="📅", font=("Arial", 40), bg=COLOR_BG, fg=COLOR_FG)
        icon_label.pack(pady=(30, 10))
        title_label = tk.Label(self, text="Timetable Management", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG)
        title_label.pack(pady=5)
        subtitle_label = tk.Label(self, text="Manage your schedule and assignments", font=FONT_SUBTITLE, bg=COLOR_BG, fg=COLOR_FG)
        subtitle_label.pack(pady=(0, 40))

        button_update = tk.Button(self, text="1. Update Details", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.show_frame(UpdateDetailsPage))
        button_update.pack(pady=10)
        button_generate = tk.Button(self, text="2. Generate Master Timetable", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.run_generator())
        button_generate.pack(pady=10)
        button_view = tk.Button(self, text="3. View Timetables", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.show_frame(ViewTimetableMenuPage))
        button_view.pack(pady=10)
        button_substitute = tk.Button(self, text="4. Manage Substitutions", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.show_frame(SubstitutePage))
        button_substitute.pack(pady=10)

# -----------------------------------------------------------------
# --- PAGE 2: UPDATE DETAILS (MENU) ---
# -----------------------------------------------------------------
class UpdateDetailsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        BackButton(self, controller, HomePage)

        icon_label = tk.Label(self, text="⚙️", font=("Arial", 40), bg=COLOR_BG, fg=COLOR_FG)
        icon_label.pack(pady=10)
        title_label = tk.Label(self, text="Update Details", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG)
        title_label.pack(pady=5)
        subtitle_label = tk.Label(self, text="Manage system configuration", font=FONT_SUBTITLE, bg=COLOR_BG, fg=COLOR_FG)
        subtitle_label.pack(pady=(0, 40))

        button_teachers = tk.Button(self, text="Manage Teachers", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.show_frame(ManageTeachersPage))
        button_teachers.pack(pady=10)
        button_classes = tk.Button(self, text="Manage Classes", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.show_frame(ManageClassesPage))
        button_classes.pack(pady=10)
        button_timings = tk.Button(self, text="Manage Class Timings", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.show_frame(ManageTimingsPage))
        button_timings.pack(pady=10)

# -----------------------------------------------------------------
# --- PAGE 3: MANAGE TEACHERS (LIST PAGE) ---
# -----------------------------------------------------------------
class ManageTeachersPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        
        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True, padx=20)
        self.content_frame = scroll_frame.get_content_frame()

        BackButton(self.content_frame, controller, UpdateDetailsPage)
        
        title_label = tk.Label(self.content_frame, text="Manage Teachers", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG)
        title_label.pack(pady=10)
        add_button = tk.Button(self.content_frame, text="Add New Teacher", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.show_frame(AddTeacherPage))
        add_button.pack(pady=20)
        
        self.list_frame = tk.Frame(self.content_frame, bg=COLOR_BG)
        self.list_frame.pack(fill="x", expand=True)
        self.refresh_data()

    def refresh_data(self):
        for widget in self.list_frame.winfo_children(): widget.destroy()
        try:
            teachers = db.get_all_teachers()
            if not teachers:
                tk.Label(self.list_frame, text="No teachers found. Add one!", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(pady=20)
                return
            header_frame = tk.Frame(self.list_frame, bg=COLOR_BG); header_frame.pack(fill="x", pady=(5,0))
            tk.Label(header_frame, text="Teacher Name", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=10)
            
            for (teacher_id, teacher_name) in teachers:
                item_frame = tk.Frame(self.list_frame, bg=COLOR_BG); item_frame.pack(fill="x", pady=5)
                tk.Label(item_frame, text=teacher_name, font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=10)
                delete_btn = tk.Button(item_frame, text="Delete", font=FONT_BACK, command=lambda t=teacher_id: self.delete_teacher(t)); delete_btn.pack(side="right", padx=10)
                edit_btn = tk.Button(item_frame, text="Edit", font=FONT_BACK, command=lambda t=teacher_id: self.go_to_edit_page(t)); edit_btn.pack(side="right")
                ttk.Separator(self.list_frame, orient='horizontal').pack(fill='x', padx=10)
        except Exception as e:
            tk.Label(self.list_frame, text=f"Error loading teachers: {e}", font=FONT_LABEL, bg="red", fg="white").pack(pady=20)

    def delete_teacher(self, teacher_id):
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete teacher {teacher_id}?"):
            try:
                db.delete_teacher(teacher_id)
                messagebox.showinfo("Success", f"Teacher {teacher_id} deleted.")
                self.refresh_data()
            except Exception as e: messagebox.showerror("Error", f"Could not delete teacher: {e}")
                
    def go_to_edit_page(self, teacher_id):
        edit_page = self.controller.frames[EditTeacherPage]
        edit_page.load_teacher_data(teacher_id)
        self.controller.show_frame(EditTeacherPage)

# -----------------------------------------------------------------
# --- PAGE 4: ADD TEACHER (FORM PAGE) ---
# -----------------------------------------------------------------
class AddTeacherPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        self.all_periods, self.all_classes, self.all_subjects = [], [], []
        self.assignments_to_add, self.availability_state, self.availability_buttons = [], {}, {}
        
        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True)
        self.form_frame = scroll_frame.get_content_frame()

        BackButton(self.form_frame, controller, ManageTeachersPage)
        title_label = tk.Label(self.form_frame, text="Add New Teacher", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG); title_label.pack(pady=10)

        tk.Label(self.form_frame, text="Teacher ID:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.id_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.id_entry.pack(anchor="w", fill="x", pady=5)
        tk.Label(self.form_frame, text="Teacher Name:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.name_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.name_entry.pack(anchor="w", fill="x", pady=5)

        self.is_class_teacher_var = tk.IntVar()
        tk.Checkbutton(self.form_frame, text="Is Class Teacher?", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, 
                       activebackground=COLOR_BG, variable=self.is_class_teacher_var).pack(anchor="w")
        tk.Label(self.form_frame, text="If yes, select class:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.class_teacher_combo = ttk.Combobox(self.form_frame, values=["[Load Classes Here]"], font=FONT_LABEL); self.class_teacher_combo.pack(anchor="w", fill="x", pady=5)

        tk.Label(self.form_frame, text="Subject Assignments:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w", pady=(10,0))
        assign_frame = tk.Frame(self.form_frame, bg=COLOR_BG); assign_frame.pack(fill="x")
        self.assign_class_combo = ttk.Combobox(assign_frame, values=["Class"], font=("Arial", 10)); self.assign_class_combo.pack(side="left", padx=5)
        self.assign_subject_combo = ttk.Combobox(assign_frame, values=["Subject"], font=("Arial", 10)); self.assign_subject_combo.pack(side="left", padx=5)
        add_assign_btn = tk.Button(assign_frame, text="+ Add", font=FONT_BACK, command=self.add_assignment); add_assign_btn.pack(side="left")
        self.assignments_label = tk.Label(self.form_frame, text="", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, wraplength=400, justify="left"); self.assignments_label.pack(anchor="w")

        tk.Label(self.form_frame, text="Weekly Availability:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w", pady=(10,0))
        tk.Button(self.form_frame, text="Apply Monday to All", font=FONT_BACK, command=self.apply_monday_to_all).pack(anchor="w")
        self.availability_grid_frame = tk.Frame(self.form_frame, bg=COLOR_BG); self.availability_grid_frame.pack(fill="x", pady=10)
        
        save_button = tk.Button(self.form_frame, text="Save Teacher", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=self.save_teacher); save_button.pack(pady=20)
        self.refresh_data()

    def refresh_data(self):
        self.assignments_to_add = []; self.assignments_label.config(text="")
        self.id_entry.delete(0, "end"); self.name_entry.delete(0, "end")
        try:
            self.all_classes = db.get_all_classes() or []; self.all_subjects = db.get_all_subjects() or []; self.all_periods = db.get_all_timeslots() or []
            class_names = [c[1] for c in self.all_classes]; subject_names = [s[1] for s in self.all_subjects]
            self.class_teacher_combo.config(values=class_names); self.assign_class_combo.config(values=class_names); self.assign_subject_combo.config(values=subject_names)
        except Exception as e: messagebox.showerror("Error", f"Failed to load form data: {e}")
        self.build_availability_grid()

    def build_availability_grid(self):
        for widget in self.availability_grid_frame.winfo_children(): widget.destroy()
        self.availability_state, self.availability_buttons = {}, {}
        if not self.all_periods: tk.Label(self.availability_grid_frame, text="No periods found. Add periods first.", bg="red", fg="white").pack(); return
        header_frame = tk.Frame(self.availability_grid_frame, bg=COLOR_BG); header_frame.pack()
        tk.Label(header_frame, text="", font=FONT_BACK, bg=COLOR_BG, fg=COLOR_FG, width=8).pack(side="left")
        for (slot_id, *_) in self.all_periods: tk.Label(header_frame, text=slot_id, font=FONT_BACK, bg=COLOR_BG, fg=COLOR_FG, width=4).pack(side="left", padx=2)
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        for day in days:
            day_frame = tk.Frame(self.availability_grid_frame, bg=COLOR_BG); day_frame.pack()
            tk.Label(day_frame, text=day[:3], font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, width=8).pack(side="left")
            for (slot_id, *_) in self.all_periods:
                key = (day, slot_id); self.availability_state[key] = 0
                btn = tk.Button(day_frame, text=" ", font=("Arial", 10), bg=COLOR_AVAIL_OFF_BG, fg=COLOR_AVAIL_OFF_FG, relief="solid", borderwidth=1, width=4, command=lambda k=key: self.toggle_availability(k))
                btn.pack(side="left", padx=2); self.availability_buttons[key] = btn

    def toggle_availability(self, key):
        if self.availability_state[key] == 0: self.availability_state[key] = 1; self.availability_buttons[key].config(bg=COLOR_AVAIL_ON_BG, fg=COLOR_AVAIL_ON_FG)
        else: self.availability_state[key] = 0; self.availability_buttons[key].config(bg=COLOR_AVAIL_OFF_BG, fg=COLOR_AVAIL_OFF_FG)

    def apply_monday_to_all(self):
        days, monday_states = ["Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], {}
        for (slot_id, *_) in self.all_periods: monday_states[slot_id] = self.availability_state[("Monday", slot_id)]
        for day in days:
            for slot_id, state in monday_states.items():
                key = (day, slot_id)
                if self.availability_state[key] != state: self.toggle_availability(key)

    def add_assignment(self):
        try:
            class_name, subject_name = self.assign_class_combo.get(), self.assign_subject_combo.get()
            if not class_name or not subject_name: messagebox.showwarning("Error", "Please select a class and select or type a subject."); return
            class_id = next(c[0] for c in self.all_classes if c[1] == class_name); subject_id = None
            existing_subject = db.get_subject_by_name(subject_name)
            if existing_subject: subject_id = existing_subject[0]
            else:
                if not messagebox.askyesno("New Subject", f"'{subject_name}' is a new subject. Do you want to create it?"): return
                new_subject_id = subject_name.upper().replace(" ", "")[:10]
                try:
                    db.add_subject(new_subject_id, subject_name); subject_id = new_subject_id
                    self.controller.frames[AddTeacherPage].refresh_data()
                    self.controller.frames[EditTeacherPage].refresh_data()
                    self.controller.frames[AddClassPage].refresh_data()
                    self.controller.frames[EditClassPage].refresh_data()
                except Exception as e: messagebox.showerror("Error", f"Could not create subject {new_subject_id}: {e}"); return
            if (class_id, subject_id) not in self.assignments_to_add:
                self.assignments_to_add.append((class_id, subject_id))
                current_text = self.assignments_label.cget("text"); self.assignments_label.config(text=f"{current_text} {class_name} -> {subject_name}\n")
        except Exception as e: messagebox.showwarning("Error", f"Could not add assignment. {e}")

    def save_teacher(self):
        try:
            t_id, t_name = self.id_entry.get(), self.name_entry.get()
            if not t_id or not t_name: messagebox.showerror("Error", "Teacher ID and Name are required."); return
            db.add_teacher(t_id, t_name)
            if self.is_class_teacher_var.get() == 1:
                class_name = self.class_teacher_combo.get(); class_id = next(c[0] for c in self.all_classes if c[1] == class_name)
                db.set_class_teacher(class_id, t_id)
            db.clear_teacher_assignments(t_id)
            for (class_id, subject_id) in self.assignments_to_add: db.add_teacher_assignment(t_id, class_id, subject_id)
            db.clear_teacher_availability(t_id)
            for key, state in self.availability_state.items():
                if state == 1: day, slot_id = key; db.add_teacher_availability(t_id, day, slot_id)
            messagebox.showinfo("Success", f"Teacher '{t_name}' saved successfully."); self.controller.show_frame(ManageTeachersPage)
        except Exception as e: messagebox.showerror("Error", f"Failed to save teacher: {e}")

# -----------------------------------------------------------------
# --- PAGE 4.5: EDIT TEACHER (FORM PAGE) ---
# -----------------------------------------------------------------
class EditTeacherPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        self.teacher_id_to_edit = None
        self.all_periods, self.all_classes, self.all_subjects = [], [], []
        self.assignments_to_add, self.availability_state, self.availability_buttons = [], {}, {}
        
        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True)
        self.form_frame = scroll_frame.get_content_frame()
        
        BackButton(self.form_frame, controller, ManageTeachersPage)
        self.title_label = tk.Label(self.form_frame, text="Edit Teacher", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG); self.title_label.pack(pady=10)
        
        tk.Label(self.form_frame, text="Teacher ID:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.id_label = tk.Label(self.form_frame, text="", font=FONT_LABEL, bg=COLOR_GRID_HEADER, fg=COLOR_FG, relief="solid", borderwidth=1); self.id_label.pack(anchor="w", fill="x", pady=5)
        tk.Label(self.form_frame, text="Teacher Name:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.name_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.name_entry.pack(anchor="w", fill="x", pady=5)

        self.is_class_teacher_var = tk.IntVar()
        tk.Checkbutton(self.form_frame, text="Is Class Teacher?", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, 
                       activebackground=COLOR_BG, variable=self.is_class_teacher_var).pack(anchor="w")
        tk.Label(self.form_frame, text="If yes, select class:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.class_teacher_combo = ttk.Combobox(self.form_frame, values=["[Load Classes Here]"], font=FONT_LABEL); self.class_teacher_combo.pack(anchor="w", fill="x", pady=5)

        tk.Label(self.form_frame, text="Subject Assignments:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w", pady=(10,0))
        assign_frame = tk.Frame(self.form_frame, bg=COLOR_BG); assign_frame.pack(fill="x")
        self.assign_class_combo = ttk.Combobox(assign_frame, values=["Class"], font=("Arial", 10)); self.assign_class_combo.pack(side="left", padx=5)
        self.assign_subject_combo = ttk.Combobox(assign_frame, values=["Subject"], font=("Arial", 10)); self.assign_subject_combo.pack(side="left", padx=5)
        add_assign_btn = tk.Button(assign_frame, text="+ Add", font=FONT_BACK, command=self.add_assignment); add_assign_btn.pack(side="left")
        self.assignments_label = tk.Label(self.form_frame, text="", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, wraplength=400, justify="left"); self.assignments_label.pack(anchor="w")

        tk.Label(self.form_frame, text="Weekly Availability:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w", pady=(10,0))
        tk.Button(self.form_frame, text="Apply Monday to All", font=FONT_BACK, command=self.apply_monday_to_all).pack(anchor="w")
        self.availability_grid_frame = tk.Frame(self.form_frame, bg=COLOR_BG); self.availability_grid_frame.pack(fill="x", pady=10)
        
        save_button = tk.Button(self.form_frame, text="Update Teacher", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=self.update_teacher); save_button.pack(pady=20)
        
    def load_teacher_data(self, teacher_id):
        self.teacher_id_to_edit = teacher_id
        self.assignments_to_add = []; self.assignments_label.config(text="")
        self.name_entry.delete(0, "end")
        self.title_label.config(text=f"Edit Teacher: {teacher_id}"); self.id_label.config(text=teacher_id)
        
        try:
            self.all_classes = db.get_all_classes() or []; self.all_subjects = db.get_all_subjects() or []; self.all_periods = db.get_all_timeslots() or []
            class_names = [c[1] for c in self.all_classes]; subject_names = [s[1] for s in self.all_subjects]
            self.class_teacher_combo.config(values=class_names); self.assign_class_combo.config(values=class_names); self.assign_subject_combo.config(values=subject_names)
            self.build_availability_grid()

            teacher = db.get_teacher_by_id(teacher_id)
            if teacher: self.name_entry.insert(0, teacher[1])

            class_teacher_info = db.get_class_teacher_for(teacher_id)
            if class_teacher_info:
                self.is_class_teacher_var.set(1); class_id = class_teacher_info[0]
                class_name = next(c[1] for c in self.all_classes if c[0] == class_id); self.class_teacher_combo.set(class_name)
            else: self.is_class_teacher_var.set(0)

            assignments = db.get_teacher_assignments(teacher_id)
            for (class_id, subject_id) in assignments:
                self.assignments_to_add.append((class_id, subject_id))
                class_name = next(c[1] for c in self.all_classes if c[0] == class_id); subject_name = next(s[1] for s in self.all_subjects if s[0] == subject_id)
                current_text = self.assignments_label.cget("text"); self.assignments_label.config(text=f"{current_text} {class_name} -> {subject_name}\n")
                
            availability = db.get_teacher_availability(teacher_id)
            for (day, slot_id) in availability:
                if (day, slot_id) in self.availability_state: self.toggle_availability((day, slot_id))
        except Exception as e: messagebox.showerror("Error", f"Failed to load teacher data: {e}")

    def refresh_data(self): pass
    def build_availability_grid(self):
        for widget in self.availability_grid_frame.winfo_children(): widget.destroy()
        self.availability_state, self.availability_buttons = {}, {}
        if not self.all_periods: tk.Label(self.availability_grid_frame, text="No periods found.", bg="red", fg="white").pack(); return
        header_frame = tk.Frame(self.availability_grid_frame, bg=COLOR_BG); header_frame.pack()
        tk.Label(header_frame, text="", font=FONT_BACK, bg=COLOR_BG, fg=COLOR_FG, width=8).pack(side="left")
        for (slot_id, *_) in self.all_periods: tk.Label(header_frame, text=slot_id, font=FONT_BACK, bg=COLOR_BG, fg=COLOR_FG, width=4).pack(side="left", padx=2)
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        for day in days:
            day_frame = tk.Frame(self.availability_grid_frame, bg=COLOR_BG); day_frame.pack()
            tk.Label(day_frame, text=day[:3], font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, width=8).pack(side="left")
            for (slot_id, *_) in self.all_periods:
                key = (day, slot_id); self.availability_state[key] = 0
                btn = tk.Button(day_frame, text=" ", font=("Arial", 10), bg=COLOR_AVAIL_OFF_BG, fg=COLOR_AVAIL_OFF_FG, relief="solid", borderwidth=1, width=4, command=lambda k=key: self.toggle_availability(k))
                btn.pack(side="left", padx=2); self.availability_buttons[key] = btn

    def toggle_availability(self, key):
        if self.availability_state[key] == 0: self.availability_state[key] = 1; self.availability_buttons[key].config(bg=COLOR_AVAIL_ON_BG, fg=COLOR_AVAIL_ON_FG)
        else: self.availability_state[key] = 0; self.availability_buttons[key].config(bg=COLOR_AVAIL_OFF_BG, fg=COLOR_AVAIL_OFF_FG)

    def apply_monday_to_all(self):
        days, monday_states = ["Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], {}
        for (slot_id, *_) in self.all_periods: monday_states[slot_id] = self.availability_state[("Monday", slot_id)]
        for day in days:
            for slot_id, state in monday_states.items():
                key = (day, slot_id)
                if self.availability_state[key] != state: self.toggle_availability(key)

    def add_assignment(self):
        try:
            class_name, subject_name = self.assign_class_combo.get(), self.assign_subject_combo.get()
            if not class_name or not subject_name: messagebox.showwarning("Error", "Please select a class and select or type a subject."); return
            class_id = next(c[0] for c in self.all_classes if c[1] == class_name); subject_id = None
            existing_subject = db.get_subject_by_name(subject_name)
            if existing_subject: subject_id = existing_subject[0]
            else:
                if not messagebox.askyesno("New Subject", f"'{subject_name}' is a new subject. Do you want to create it?"): return
                new_subject_id = subject_name.upper().replace(" ", "")[:10]
                try:
                    db.add_subject(new_subject_id, subject_name); subject_id = new_subject_id
                    self.controller.frames[AddTeacherPage].refresh_data()
                    self.controller.frames[EditTeacherPage].refresh_data()
                    self.controller.frames[AddClassPage].refresh_data()
                    self.controller.frames[EditClassPage].refresh_data()
                except Exception as e: messagebox.showerror("Error", f"Could not create subject {new_subject_id}: {e}"); return
            if (class_id, subject_id) not in self.assignments_to_add:
                self.assignments_to_add.append((class_id, subject_id))
                current_text = self.assignments_label.cget("text"); self.assignments_label.config(text=f"{current_text} {class_name} -> {subject_name}\n")
        except Exception as e: messagebox.showwarning("Error", f"Could not add assignment. {e}")

    def update_teacher(self):
        try:
            t_id, t_name = self.teacher_id_to_edit, self.name_entry.get()
            if not t_id or not t_name: messagebox.showerror("Error", "Teacher Name is required."); return
            db.update_teacher(t_id, t_name)
            db.execute_query("UPDATE Classes SET class_teacher_id = NULL WHERE class_teacher_id = ?", (t_id,), commit=True)
            if self.is_class_teacher_var.get() == 1:
                class_name = self.class_teacher_combo.get(); class_id = next(c[0] for c in self.all_classes if c[1] == class_name)
                db.set_class_teacher(class_id, t_id)
            db.clear_teacher_assignments(t_id)
            for (class_id, subject_id) in self.assignments_to_add: db.add_teacher_assignment(t_id, class_id, subject_id)
            db.clear_teacher_availability(t_id)
            for key, state in self.availability_state.items():
                if state == 1: day, slot_id = key; db.add_teacher_availability(t_id, day, slot_id)
            messagebox.showinfo("Success", f"Teacher '{t_name}' updated successfully."); self.controller.show_frame(ManageTeachersPage)
        except Exception as e: messagebox.showerror("Error", f"Failed to update teacher: {e}")

# -----------------------------------------------------------------
# --- PAGE 5: MANAGE CLASSES (LIST PAGE) ---
# -----------------------------------------------------------------
class ManageClassesPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        
        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True, padx=20)
        self.content_frame = scroll_frame.get_content_frame()
        
        BackButton(self.content_frame, controller, UpdateDetailsPage)
        title_label = tk.Label(self.content_frame, text="Manage Classes", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG)
        title_label.pack(pady=10)
        add_button = tk.Button(self.content_frame, text="Add New Class", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: controller.show_frame(AddClassPage))
        add_button.pack(pady=20)
        self.list_frame = tk.Frame(self.content_frame, bg=COLOR_BG)
        self.list_frame.pack(fill="x", expand=True)
        self.refresh_data()

    def refresh_data(self):
        for widget in self.list_frame.winfo_children(): widget.destroy()
        try:
            classes = db.get_all_classes()
            if not classes:
                tk.Label(self.list_frame, text="No classes found. Add one!", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(pady=20)
                return
            header_frame = tk.Frame(self.list_frame, bg=COLOR_BG); header_frame.pack(fill="x", pady=(5,0))
            tk.Label(header_frame, text="Class Name", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=10)
            for (class_id, class_name) in classes:
                item_frame = tk.Frame(self.list_frame, bg=COLOR_BG); item_frame.pack(fill="x", pady=5)
                tk.Label(item_frame, text=class_name, font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=10)
                delete_btn = tk.Button(item_frame, text="Delete", font=FONT_BACK, command=lambda c=class_id: self.delete_class(c)); delete_btn.pack(side="right", padx=10)
                edit_btn = tk.Button(item_frame, text="Edit", font=FONT_BACK, command=lambda c=class_id: self.go_to_edit_page(c))
                edit_btn.pack(side="right")
                ttk.Separator(self.list_frame, orient='horizontal').pack(fill='x', padx=10)
        except Exception as e:
            tk.Label(self.list_frame, text=f"Error loading classes: {e}", font=FONT_LABEL, bg="red", fg="white").pack(pady=20)

    def delete_class(self, class_id):
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete class {class_id}?"):
            try:
                db.delete_class(class_id)
                messagebox.showinfo("Success", f"Class {class_id} deleted.")
                self.refresh_data()
            except Exception as e: messagebox.showerror("Error", f"Could not delete class: {e}")
                
    def go_to_edit_page(self, class_id):
        edit_page = self.controller.frames[EditClassPage]
        edit_page.load_class_data(class_id)
        self.controller.show_frame(EditClassPage)

# -----------------------------------------------------------------
# --- PAGE 6: ADD CLASS (FORM PAGE) ---
# -----------------------------------------------------------------
class AddClassPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        self.all_subjects = []
        self.linked_subjects_to_add = []

        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True, padx=20)
        self.form_frame = scroll_frame.get_content_frame()

        BackButton(self.form_frame, controller, ManageClassesPage)
        title_label = tk.Label(self.form_frame, text="Add New Class", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG)
        title_label.pack(pady=10)

        tk.Label(self.form_frame, text="Class ID (e.g., C9A):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.id_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.id_entry.pack(anchor="w", fill="x", pady=5)
        tk.Label(self.form_frame, text="Class Name (e.g., Grade 9A):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.name_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.name_entry.pack(anchor="w", fill="x", pady=5)

        tk.Label(self.form_frame, text="Linked Subjects (Electives):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w", pady=(10,0))
        link_frame = tk.Frame(self.form_frame, bg=COLOR_BG); link_frame.pack(fill="x")
        self.link_subject_1_combo = ttk.Combobox(link_frame, values=["Subject 1"], font=("Arial", 10)); self.link_subject_1_combo.pack(side="left", padx=5)
        self.link_subject_2_combo = ttk.Combobox(link_frame, values=["Subject 2"], font=("Arial", 10)); self.link_subject_2_combo.pack(side="left", padx=5)
        add_link_btn = tk.Button(link_frame, text="+ Add Link", font=FONT_BACK, command=self.add_link); add_link_btn.pack(side="left")
        self.links_label = tk.Label(self.form_frame, text="", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, wraplength=400, justify="left"); self.links_label.pack(anchor="w")

        save_button = tk.Button(self.form_frame, text="Save Class", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=self.save_class); save_button.pack(pady=20)
        self.refresh_data()

    def refresh_data(self):
        self.id_entry.delete(0, "end"); self.name_entry.delete(0, "end")
        self.linked_subjects_to_add = []; self.links_label.config(text="")
        try:
            self.all_subjects = db.get_all_subjects() or []
            subject_names = [s[1] for s in self.all_subjects]
            self.link_subject_1_combo.config(values=subject_names); self.link_subject_2_combo.config(values=subject_names)
        except Exception as e: messagebox.showerror("Error", f"Failed to load subjects: {e}")

    def add_link(self):
        try:
            sub1_name, sub2_name = self.link_subject_1_combo.get(), self.link_subject_2_combo.get()
            sub1_id = next(s[0] for s in self.all_subjects if s[1] == sub1_name); sub2_id = next(s[0] for s in self.all_subjects if s[1] == sub2_name)
            if sub1_id == sub2_id: messagebox.showwarning("Warning", "Cannot link a subject to itself."); return
            if (sub1_id, sub2_id) not in self.linked_subjects_to_add:
                self.linked_subjects_to_add.append((sub1_id, sub2_id))
                current_text = self.links_label.cget("text"); self.links_label.config(text=f"{current_text} {sub1_name} <-> {sub2_name}\n")
        except Exception: messagebox.showwarning("Error", "Select two different subjects to link.")

    def save_class(self):
        try:
            c_id, c_name = self.id_entry.get(), self.name_entry.get()
            if not c_id or not c_name: messagebox.showerror("Error", "Class ID and Name are required."); return
            db.add_class(c_id, c_name, None)
            db.clear_linked_subjects(c_id)
            for (sub1_id, sub2_id) in self.linked_subjects_to_add: db.add_linked_subject(c_id, sub1_id, sub2_id)
            messagebox.showinfo("Success", f"Class '{c_name}' saved successfully."); self.controller.show_frame(ManageClassesPage)
        except Exception as e: messagebox.showerror("Error", f"Failed to save class: {e}")

# -----------------------------------------------------------------
# --- PAGE 6.5: EDIT CLASS (FORM PAGE) ---
# -----------------------------------------------------------------
class EditClassPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        self.class_id_to_edit = None
        self.all_subjects = []
        self.linked_subjects_to_add = []

        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True, padx=20)
        self.form_frame = scroll_frame.get_content_frame()

        BackButton(self.form_frame, controller, ManageClassesPage)
        self.title_label = tk.Label(self.form_frame, text="Edit Class", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG); self.title_label.pack(pady=10)

        tk.Label(self.form_frame, text="Class ID:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.id_label = tk.Label(self.form_frame, text="", font=FONT_LABEL, bg=COLOR_GRID_HEADER, fg=COLOR_FG, relief="solid", borderwidth=1); self.id_label.pack(anchor="w", fill="x", pady=5)
        tk.Label(self.form_frame, text="Class Name:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.name_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.name_entry.pack(anchor="w", fill="x", pady=5)

        tk.Label(self.form_frame, text="Linked Subjects (Electives):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w", pady=(10,0))
        link_frame = tk.Frame(self.form_frame, bg=COLOR_BG); link_frame.pack(fill="x")
        self.link_subject_1_combo = ttk.Combobox(link_frame, values=["Subject 1"], font=("Arial", 10)); self.link_subject_1_combo.pack(side="left", padx=5)
        self.link_subject_2_combo = ttk.Combobox(link_frame, values=["Subject 2"], font=("Arial", 10)); self.link_subject_2_combo.pack(side="left", padx=5)
        add_link_btn = tk.Button(link_frame, text="+ Add Link", font=FONT_BACK, command=self.add_link); add_link_btn.pack(side="left")
        self.links_label = tk.Label(self.form_frame, text="", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, wraplength=400, justify="left"); self.links_label.pack(anchor="w")

        save_button = tk.Button(self.form_frame, text="Update Class", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=self.update_class); save_button.pack(pady=20)
        
    def load_class_data(self, class_id):
        self.class_id_to_edit = class_id
        self.name_entry.delete(0, "end")
        self.linked_subjects_to_add = []
        self.links_label.config(text="")
        self.title_label.config(text=f"Edit Class: {class_id}")
        self.id_label.config(text=class_id)
        
        try:
            self.all_subjects = db.get_all_subjects() or []
            subject_names = [s[1] for s in self.all_subjects]
            self.link_subject_1_combo.config(values=subject_names); self.link_subject_2_combo.config(values=subject_names)
            
            _class = db.get_class_by_id(class_id)
            if _class: self.name_entry.insert(0, _class[1])
            
            links = db.get_linked_subjects_for_class(class_id)
            for (sub1_id, sub2_id) in links:
                self.linked_subjects_to_add.append((sub1_id, sub2_id))
                sub1_name = next(s[1] for s in self.all_subjects if s[0] == sub1_id)
                sub2_name = next(s[1] for s in self.all_subjects if s[0] == sub2_id)
                current_text = self.links_label.cget("text"); self.links_label.config(text=f"{current_text} {sub1_name} <-> {sub2_name}\n")
        except Exception as e: messagebox.showerror("Error", f"Failed to load class data: {e}")

    def refresh_data(self): pass

    def add_link(self):
        try:
            sub1_name, sub2_name = self.link_subject_1_combo.get(), self.link_subject_2_combo.get()
            sub1_id = next(s[0] for s in self.all_subjects if s[1] == sub1_name); sub2_id = next(s[0] for s in self.all_subjects if s[1] == sub2_name)
            if sub1_id == sub2_id: messagebox.showwarning("Warning", "Cannot link a subject to itself."); return
            if (sub1_id, sub2_id) not in self.linked_subjects_to_add:
                self.linked_subjects_to_add.append((sub1_id, sub2_id))
                current_text = self.links_label.cget("text"); self.links_label.config(text=f"{current_text} {sub1_name} <-> {sub2_name}\n")
        except Exception: messagebox.showwarning("Error", "Select two different subjects to link.")

    def update_class(self):
        try:
            c_id, c_name = self.class_id_to_edit, self.name_entry.get()
            if not c_id or not c_name: messagebox.showerror("Error", "Class Name is required."); return
            
            db.update_class(c_id, c_name)
            
            db.clear_linked_subjects(c_id)
            for (sub1_id, sub2_id) in self.linked_subjects_to_add:
                db.add_linked_subject(c_id, sub1_id, sub2_id)
            
            messagebox.showinfo("Success", f"Class '{c_name}' updated successfully."); self.controller.show_frame(ManageClassesPage)
        except Exception as e: messagebox.showerror("Error", f"Failed to update class: {e}")

# -----------------------------------------------------------------
# --- PAGE 7: MANAGE TIMINGS (LIST PAGE) ---
# -----------------------------------------------------------------
class ManageTimingsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller

        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True, padx=20)
        self.content_frame = scroll_frame.get_content_frame()
        
        BackButton(self.content_frame, controller, UpdateDetailsPage)
        title_label = tk.Label(self.content_frame, text="Manage Class Timings", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG)
        title_label.pack(pady=10)
        add_button = tk.Button(
            self.content_frame, text="Add New Period", font=FONT_BUTTON,
            bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2,
            command=lambda: controller.show_frame(AddTimingPage)
        )
        add_button.pack(pady=20)
        self.list_frame = tk.Frame(self.content_frame, bg=COLOR_BG)
        self.list_frame.pack(fill="x", expand=True)
        self.refresh_data()

    def refresh_data(self):
        for widget in self.list_frame.winfo_children(): widget.destroy()
        try:
            timeslots = db.get_all_timeslots()
            if not timeslots:
                tk.Label(self.list_frame, text="No periods found. Add one!", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(pady=20)
                return

            header_frame = tk.Frame(self.list_frame, bg=COLOR_BG); header_frame.pack(fill="x", pady=(5,0))
            tk.Label(header_frame, text="Period ID", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=10)
            tk.Label(header_frame, text="Time", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=10)
            tk.Label(header_frame, text="Fixed", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=10)
            
            for (slot_id, start_time, end_time, is_fixed, fixed_day) in timeslots:
                item_frame = tk.Frame(self.list_frame, bg=COLOR_BG); item_frame.pack(fill="x", pady=5)
                time_str = f"{format_timedelta_to_time(start_time)} - {format_timedelta_to_time(end_time)}"
                fixed_str = f"Yes ({fixed_day})" if is_fixed == 'Yes' else "No"
                
                tk.Label(item_frame, text=slot_id, font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, width=8).pack(side="left", padx=5)
                tk.Label(item_frame, text=time_str, font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, width=15).pack(side="left", padx=5)
                tk.Label(item_frame, text=fixed_str, font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, width=12).pack(side="left", padx=5)
                
                delete_btn = tk.Button(item_frame, text="Delete", font=FONT_BACK, command=lambda s=slot_id: self.delete_period(s)); delete_btn.pack(side="right", padx=10)
                edit_btn = tk.Button(item_frame, text="Edit", font=FONT_BACK, command=lambda s=slot_id: self.go_to_edit_page(s))
                edit_btn.pack(side="right")
                
                ttk.Separator(self.list_frame, orient='horizontal').pack(fill='x', padx=10)
        except Exception as e:
            tk.Label(self.list_frame, text=f"Error loading periods: {e}", font=FONT_LABEL, bg="red", fg="white").pack(pady=20)

    def delete_period(self, slot_id):
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete period {slot_id}?"):
            try:
                db.delete_timeslot(slot_id)
                messagebox.showinfo("Success", f"Period {slot_id} deleted.")
                self.refresh_data()
            except Exception as e:
                messagebox.showerror("Error", f"Could not delete period: {e}")
                
    def go_to_edit_page(self, slot_id):
        edit_page = self.controller.frames[EditTimingPage]
        edit_page.load_period_data(slot_id)
        self.controller.show_frame(EditTimingPage)

# -----------------------------------------------------------------
# --- PAGE 8: ADD TIMING (FORM PAGE) ---
# -----------------------------------------------------------------
class AddTimingPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        
        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True, padx=20)
        self.form_frame = scroll_frame.get_content_frame()
        
        BackButton(self.form_frame, controller, ManageTimingsPage)
        title_label = tk.Label(self.form_frame, text="Add New Period", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG)
        title_label.pack(pady=10)

        tk.Label(self.form_frame, text="Period ID (e.g., P1):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.id_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.id_entry.pack(anchor="w", fill="x", pady=5)
        tk.Label(self.form_frame, text="Start Time (HH:MM e.g., 09:00):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.start_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.start_entry.pack(anchor="w", fill="x", pady=5)
        tk.Label(self.form_frame, text="End Time (HH:MM e.g., 09:40):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.end_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.end_entry.pack(anchor="w", fill="x", pady=5)

        self.is_fixed_var = tk.StringVar(value="No")
        tk.Checkbutton(self.form_frame, text="Is this a fixed period (e.g., CCA)?", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, 
                       activebackground=COLOR_BG, variable=self.is_fixed_var, onvalue="Yes", offvalue="No").pack(anchor="w")
        tk.Label(self.form_frame, text="If yes, on which day?", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.fixed_day_combo = ttk.Combobox(self.form_frame, values=["None", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], font=FONT_LABEL)
        self.fixed_day_combo.pack(anchor="w", fill="x", pady=5); self.fixed_day_combo.set("None")

        save_button = tk.Button(self.form_frame, text="Save Period", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=self.save_period); save_button.pack(pady=20)
        self.refresh_data()

    def refresh_data(self):
        self.id_entry.delete(0, "end"); self.start_entry.delete(0, "end"); self.end_entry.delete(0, "end")
        self.is_fixed_var.set("No"); self.fixed_day_combo.set("None")

    def save_period(self):
        try:
            p_id, p_start, p_end = self.id_entry.get(), self.start_entry.get(), self.end_entry.get()
            is_fixed, fixed_day = self.is_fixed_var.get(), self.fixed_day_combo.get()
            if not p_id or not p_start or not p_end: messagebox.showerror("Error", "All fields are required."); return
            if is_fixed == 'Yes' and fixed_day == 'None': messagebox.showerror("Error", "A fixed period must have a day selected."); return
            if is_fixed == 'No': fixed_day = "None"
            db.add_timeslot(p_id, p_start, p_end, is_fixed, fixed_day)
            messagebox.showinfo("Success", f"Period '{p_id}' saved successfully."); self.controller.show_frame(ManageTimingsPage)
        except Exception as e: messagebox.showerror("Error", f"Failed to save period: {e}. Check if ID is unique.")
        
# -----------------------------------------------------------------
# --- PAGE 8.5: EDIT TIMING (FORM PAGE) ---
# -----------------------------------------------------------------
class EditTimingPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        self.period_id_to_edit = None
        
        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True, padx=20)
        self.form_frame = scroll_frame.get_content_frame()
        
        BackButton(self.form_frame, controller, ManageTimingsPage)
        self.title_label = tk.Label(self.form_frame, text="Edit Period", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG); self.title_label.pack(pady=10)

        tk.Label(self.form_frame, text="Period ID:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.id_label = tk.Label(self.form_frame, text="", font=FONT_LABEL, bg=COLOR_GRID_HEADER, fg=COLOR_FG, relief="solid", borderwidth=1); self.id_label.pack(anchor="w", fill="x", pady=5)
        tk.Label(self.form_frame, text="Start Time (HH:MM e.g., 09:00):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.start_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.start_entry.pack(anchor="w", fill="x", pady=5)
        tk.Label(self.form_frame, text="End Time (HH:MM e.g., 09:40):", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.end_entry = tk.Entry(self.form_frame, font=FONT_LABEL, width=30); self.end_entry.pack(anchor="w", fill="x", pady=5)

        self.is_fixed_var = tk.StringVar(value="No")
        tk.Checkbutton(self.form_frame, text="Is this a fixed period (e.g., CCA)?", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG, 
                       activebackground=COLOR_BG, variable=self.is_fixed_var, onvalue="Yes", offvalue="No").pack(anchor="w")
        tk.Label(self.form_frame, text="If yes, on which day?", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(anchor="w")
        self.fixed_day_combo = ttk.Combobox(self.form_frame, values=["None", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], font=FONT_LABEL)
        self.fixed_day_combo.pack(anchor="w", fill="x", pady=5)

        save_button = tk.Button(self.form_frame, text="Update Period", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=self.update_period); save_button.pack(pady=20)

    def load_period_data(self, slot_id):
        self.period_id_to_edit = slot_id
        self.title_label.config(text=f"Edit Period: {slot_id}")
        self.id_label.config(text=slot_id)
        self.start_entry.delete(0, "end"); self.end_entry.delete(0, "end")
        try:
            period = db.get_period_by_id(slot_id)
            if period:
                (_, start_time, end_time, is_fixed, fixed_day) = period
                self.start_entry.insert(0, format_timedelta_to_time(start_time))
                self.end_entry.insert(0, format_timedelta_to_time(end_time))
                self.is_fixed_var.set(is_fixed)
                self.fixed_day_combo.set(fixed_day)
        except Exception as e: messagebox.showerror("Error", f"Failed to load period data: {e}")

    def refresh_data(self): pass

    def update_period(self):
        try:
            p_id = self.period_id_to_edit
            p_start, p_end = self.start_entry.get(), self.end_entry.get()
            is_fixed, fixed_day = self.is_fixed_var.get(), self.fixed_day_combo.get()
            if not p_id or not p_start or not p_end: messagebox.showerror("Error", "All fields are required."); return
            if is_fixed == 'Yes' and fixed_day == 'None': messagebox.showerror("Error", "A fixed period must have a day selected."); return
            if is_fixed == 'No': fixed_day = "None"
            db.update_period(p_id, p_start, p_end, is_fixed, fixed_day)
            messagebox.showinfo("Success", f"Period '{p_id}' updated successfully."); self.controller.show_frame(ManageTimingsPage)
        except Exception as e: messagebox.showerror("Error", f"Failed to update period: {e}.")

# -----------------------------------------------------------------
# --- PAGE 9: SUBSTITUTE (FORM PAGE) ---
# -----------------------------------------------------------------
class SubstitutePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        self.all_teachers_data = []

        scroll_frame = ScrollableFrame(self); scroll_frame.pack(fill="both", expand=True, padx=20)
        self.content_frame = scroll_frame.get_content_frame()
        
        BackButton(self.content_frame, controller, HomePage)
        title_label = tk.Label(self.content_frame, text="Manage Absent Teachers", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG); title_label.pack(pady=10)
        
        add_frame = tk.Frame(self.content_frame, bg=COLOR_BG)
        add_frame.pack(pady=10)
        tk.Label(add_frame, text="Add Teacher to Absent List:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=5)
        self.teacher_combo = ttk.Combobox(add_frame, values=["[Load Teachers Here]"], font=FONT_LABEL); self.teacher_combo.pack(side="left", padx=5)
        add_btn = tk.Button(add_frame, text="+ Add", font=FONT_BACK, command=self.add_absent); add_btn.pack(side="left")

        run_button = tk.Button(self.content_frame, text="Generate Temporary Substitution Timetable", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=35, height=2, command=self.run_substitution_script)
        run_button.pack(pady=20)
        
        tk.Label(self.content_frame, text="Current Absent List:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack()
        self.list_frame = tk.Frame(self.content_frame, bg=COLOR_BG)
        self.list_frame.pack(fill="x", expand=True, pady=10)
        
        self.refresh_data()

    def refresh_data(self):
        for widget in self.list_frame.winfo_children(): widget.destroy()
        try:
            self.all_teachers_data = db.get_all_teachers() or []
            teacher_names = [t[1] for t in self.all_teachers_data]
            self.teacher_combo.config(values=teacher_names)
            if teacher_names: self.teacher_combo.current(0)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load teachers: {e}")

        try:
            absent_teachers = db.get_absent_teachers()
            if not absent_teachers:
                tk.Label(self.list_frame, text="No teachers are currently marked absent.", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(pady=10)
                return
            
            for (teacher_id, teacher_name) in absent_teachers:
                item_frame = tk.Frame(self.list_frame, bg=COLOR_BG); item_frame.pack(fill="x", pady=2)
                tk.Label(item_frame, text=teacher_name, font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(side="left", padx=10)
                delete_btn = tk.Button(item_frame, text="Delete", font=FONT_BACK, command=lambda t=teacher_id: self.delete_absent(t)); delete_btn.pack(side="right", padx=10)
                ttk.Separator(self.list_frame, orient='horizontal').pack(fill='x', padx=10)
        except Exception as e:
            tk.Label(self.list_frame, text=f"Error loading absent list: {e}", font=FONT_LABEL, bg="red", fg="white").pack(pady=20)
            
    def add_absent(self):
        try:
            teacher_name = self.teacher_combo.get()
            if not teacher_name: return
            teacher_id = next(t[0] for t in self.all_teachers_data if t[1] == teacher_name)
            
            db.add_absent_teacher(teacher_id)
            self.refresh_data()
        except Exception as e:
            messagebox.showerror("Error", f"Could not add teacher. Are they already on the list?\n{e}")
            
    def delete_absent(self, teacher_id):
        try:
            db.delete_absent_teacher(teacher_id)
            self.refresh_data()
        except Exception as e:
            messagebox.showerror("Error", f"Could not delete teacher: {e}")

    def run_substitution_script(self):
        try:
            messagebox.showinfo("Working", "Generating temporary substitution timetable... Click OK to begin.")
            report = sub.run_full_substitution()
            messagebox.showinfo("Success", report)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to run substitution: {e}")

# -----------------------------------------------------------------
# --- PAGE 10: VIEW TIMETABLE (MENU) ---
# -----------------------------------------------------------------
class ViewTimetableMenuPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        BackButton(self, controller, HomePage)

        icon_label = tk.Label(self, text="🗓️", font=("Arial", 40), bg=COLOR_BG, fg=COLOR_FG); icon_label.pack(pady=10)
        title_label = tk.Label(self, text="View Timetable", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG); title_label.pack(pady=5)
        subtitle_label = tk.Label(self, text="Select a view mode", font=FONT_SUBTITLE, bg=COLOR_BG, fg=COLOR_FG); subtitle_label.pack(pady=(0, 40))

        button_class = tk.Button(self, text="View Master Timetable (by Class)", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: self.go_to_display('class')); button_class.pack(pady=10)
        button_teacher = tk.Button(self, text="View Master Timetable (by Teacher)", font=FONT_BUTTON, bg=COLOR_BTN_BG, fg=COLOR_BTN_FG, width=30, height=2, command=lambda: self.go_to_display('teacher')); button_teacher.pack(pady=10)
        
        ttk.Separator(self, orient='horizontal').pack(fill='x', padx=40, pady=20)
        
        button_temp_class = tk.Button(self, text="View Substituted Timetable (by Class)", font=FONT_BUTTON, bg=COLOR_BTN_SEC_BG, fg=COLOR_BTN_SEC_FG, width=30, height=2, command=lambda: self.go_to_display('temp_class')); button_temp_class.pack(pady=10)
        button_temp_teacher = tk.Button(self, text="View Substituted Timetable (by Teacher)", font=FONT_BUTTON, bg=COLOR_BTN_SEC_BG, fg=COLOR_BTN_SEC_FG, width=30, height=2, command=lambda: self.go_to_display('temp_teacher')); button_temp_teacher.pack(pady=10)
        
    def go_to_display(self, mode):
        display_frame = self.controller.frames[ViewTimetableDisplayPage]
        display_frame.set_view_mode(mode)
        self.controller.show_frame(ViewTimetableDisplayPage)

# -----------------------------------------------------------------
# --- PAGE 11: VIEW TIMETABLE (DISPLAY) ---
# -----------------------------------------------------------------
class ViewTimetableDisplayPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        self.view_mode = 'class'; self.all_classes, self.all_teachers, self.all_periods = [], [], []
        
        BackButton(self, controller, ViewTimetableMenuPage)
        self.title_label = tk.Label(self, text="View Timetable", font=FONT_TITLE, bg=COLOR_BG, fg=COLOR_FG); self.title_label.pack(pady=10)
        self.controls_frame = tk.Frame(self, bg=COLOR_BG); self.controls_frame.pack(pady=10, padx=20, fill="x")
        self.select_label = tk.Label(self.controls_frame, text="Select:", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG); self.select_label.pack(side="left")
        self.view_combo = ttk.Combobox(self.controls_frame, values=[""], font=FONT_LABEL); self.view_combo.pack(side="left", fill="x", expand=True, padx=10)
        self.view_combo.bind("<<ComboboxSelected>>", self.draw_grid)
        export_button = tk.Button(self.controls_frame, text="Export to CSV", font=FONT_BACK, bg=COLOR_BTN_SEC_BG, fg=COLOR_BTN_SEC_FG, command=self.export_to_csv); export_button.pack(side="right")
        
        grid_main_frame = tk.Frame(self, bg=COLOR_BG, relief="solid", borderwidth=1); grid_main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        self.grid_canvas = tk.Canvas(grid_main_frame, bg=COLOR_BG, highlightthickness=0)
        grid_scrollbar = tk.Scrollbar(grid_main_frame, orient="vertical", command=self.grid_canvas.yview)
        self.grid_frame = tk.Frame(self.grid_canvas, bg=COLOR_BG)
        self.grid_frame.bind("<Configure>", lambda e: self.grid_canvas.configure(scrollregion=self.grid_canvas.bbox("all")))
        self.grid_canvas.create_window((0, 0), window=self.grid_frame, anchor="nw"); self.grid_canvas.configure(yscrollcommand=grid_scrollbar.set)
        self.grid_canvas.pack(side="left", fill="both", expand=True); grid_scrollbar.pack(side="right", fill="y")

        tk.Label(self.grid_frame, text="[Select an item from the dropdown to view timetable]", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(pady=50)
        bind_mousewheel(self, self.grid_canvas)

    def set_view_mode(self, mode): self.view_mode = mode; self.refresh_data()
    
    def refresh_data(self):
        """Loads the correct items into the dropdown based on view_mode."""
        for widget in self.grid_frame.winfo_children(): widget.destroy()
        tk.Label(self.grid_frame, text="[Select an item from the dropdown...]", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_FG).pack(pady=50)
        
        try:
            self.all_periods = db.get_all_timeslots() or []
            self.all_classes = db.get_all_classes() or []
            self.all_teachers = db.get_all_teachers() or []
            
            if self.view_mode == 'class':
                self.title_label.config(text="View Master Timetable (by Class)")
                self.select_label.config(text="Select Class:")
                self.view_combo.config(values=[c[1] for c in self.all_classes])
                if self.all_classes: self.view_combo.current(0)
                
            elif self.view_mode == 'teacher':
                self.title_label.config(text="View Master Timetable (by Teacher)")
                self.select_label.config(text="Select Teacher:")
                self.view_combo.config(values=[t[1] for t in self.all_teachers])
                if self.all_teachers: self.view_combo.current(0)
                
            elif self.view_mode == 'temp_class':
                self.title_label.config(text="View Substituted Timetable (by Class)")
                self.select_label.config(text="Select Affected Class:")
                affected_classes = db.get_affected_classes_temp() or []
                self.view_combo.config(values=[c[1] for c in affected_classes])
                if affected_classes: self.view_combo.current(0)
                
            elif self.view_mode == 'temp_teacher':
                self.title_label.config(text="View Substitution Report (by Teacher)")
                self.select_label.config(text="Select Absent Teacher:")
                absent_teachers = db.get_absent_teachers() or []
                self.view_combo.config(values=[t[1] for t in absent_teachers])
                if absent_teachers: self.view_combo.current(0)
                
            self.draw_grid() # Draw grid for the first item
        except Exception as e: messagebox.showerror("Error", f"Failed to load data: {e}")

    def draw_grid(self, event=None):
        for widget in self.grid_frame.winfo_children(): widget.destroy()
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        
        header_frame = tk.Frame(self.grid_frame, bg=COLOR_GRID_HEADER); header_frame.pack(fill="x")
        tk.Label(header_frame, text="Day", font=FONT_GRID_HEADER, bg=COLOR_GRID_HEADER, fg=COLOR_FG, width=10, borderwidth=1, relief="solid").pack(side="left")
        for (slot_id, *_) in self.all_periods: tk.Label(header_frame, text=slot_id, font=FONT_GRID_HEADER, bg=COLOR_GRID_HEADER, fg=COLOR_FG, width=10, borderwidth=1, relief="solid").pack(side="left")

        self.data_for_export = {} 
        try:
            if self.view_mode == 'class':
                class_name = self.view_combo.get();
                if not class_name: return
                class_id = next(c[0] for c in self.all_classes if c[1] == class_name)
                raw_data = db.get_timetable_by_class(class_id) 
                for (day, slot, subject, teacher) in raw_data: self.data_for_export[(day, slot)] = f"{subject}\n{teacher or 'N/A'}"
            
            elif self.view_mode == 'teacher':
                teacher_name = self.view_combo.get();
                if not teacher_name: return
                teacher_id = next(t[0] for t in self.all_teachers if t[1] == teacher_name)
                raw_data = db.get_timetable_by_teacher(teacher_id)
                for (day, slot, subject, class_name) in raw_data: self.data_for_export[(day, slot)] = f"{subject}\n{class_name}"
            
            elif self.view_mode == 'temp_class':
                class_name = self.view_combo.get();
                if not class_name: return
                class_id = next(c[0] for c in self.all_classes if c[1] == class_name)
                master_data = db.get_master_timetable_for_class(class_id)
                temp_data = db.get_temp_timetable_for_class(class_id)
                for key, (subject, teacher) in temp_data.items():
                    self.data_for_export[key] = (f"{subject}\n{teacher}", key not in master_data or master_data[key] != (subject, teacher))
            
            elif self.view_mode == 'temp_teacher':
                teacher_name = self.view_combo.get();
                if not teacher_name: return
                teacher_id = next(t[0] for t in self.all_teachers if t[1] == teacher_name)
                raw_data = db.get_absent_teacher_report(teacher_id)
                for (day, slot, class_name, orig_sub, sub_teach, sub_sub) in raw_data:
                    self.data_for_export[(day, slot)] = f"{orig_sub} ({class_name})\nCover: {sub_teach or 'N/A'} ({sub_sub})"

        except Exception as e: tk.Label(self.grid_frame, text=f"Error loading grid: {e}", bg="red", fg="white").pack(); return

        for day in days:
            day_frame = tk.Frame(self.grid_frame, bg=COLOR_BG); day_frame.pack(fill="x")
            tk.Label(day_frame, text=day, font=FONT_GRID_HEADER, bg=COLOR_GRID_HEADER, fg=COLOR_FG, width=10, height=3, borderwidth=1, relief="solid").pack(side="left")
            for (slot_id, *_) in self.all_periods:
                key = (day, slot_id)
                cell_data = self.data_for_export.get(key)
                
                cell_text = ""
                bg_color = COLOR_BG
                fg_color = COLOR_FG
                
                if isinstance(cell_data, tuple): # This is for temp_class mode
                    cell_text = cell_data[0]
                    is_highlighted = cell_data[1]
                    if is_highlighted: bg_color = COLOR_HIGHLIGHT
                elif cell_data: # For all other modes
                    cell_text = cell_data
                
                if "CCA" in cell_text or "Proxy" in cell_text:
                    bg_color = COLOR_SPECIAL_BG
                    fg_color = COLOR_SPECIAL_FG

                tk.Label(day_frame, text=cell_text, font=FONT_GRID, bg=bg_color, fg=fg_color, width=10, height=3, borderwidth=1, relief="solid", wraplength=80).pack(side="left")

    def export_to_csv(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            title="Save Timetable as CSV"
        )
        if not filename: return
        
        try:
            headers = ["Day"] + [p[0] for p in self.all_periods]
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                
                for day in days:
                    row = [day]
                    for (slot_id, *_) in self.all_periods:
                        cell_data = self.data_for_export.get((day, slot_id))
                        cell_text = ""
                        if isinstance(cell_data, tuple):
                            cell_text = cell_data[0]
                        elif cell_data:
                            cell_text = cell_data
                        
                        cell_text = cell_text.replace("\n", " ") 
                        row.append(cell_text)
                    writer.writerow(row)
                    
            messagebox.showinfo("Success", f"Timetable exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")

# -----------------------------------------------------------------
# --- Reusable Back Button Class ---
# -----------------------------------------------------------------
class BackButton(tk.Button):
    """A reusable 'Back' button for the top-left of a page."""
    def __init__(self, parent, controller, destination_page):
        super().__init__(
            parent, text=f"← Back", font=FONT_BACK, bg=COLOR_BG, fg=COLOR_FG,
            relief="flat", borderwidth=0,
            command=lambda: controller.show_frame(destination_page)
        )
        self.pack(anchor="w", padx=20, pady=20)

# --- Run the Application ---
if __name__ == "__main__":
    app = TimetableApp()
    app.mainloop()