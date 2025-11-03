
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from datetime import datetime
import csv
# ============= DATABASE SETUP =============
def init_db():
    conn = sqlite3.connect("attendance_system.db")
    c = conn.cursor()
    # Students Table
    c.execute('''CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    roll_no TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    department TEXT NOT NULL
                )''')
    # Attendance Table
    c.execute('''CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    roll_no TEXT,
                    date TEXT,
                    status TEXT,
                    FOREIGN KEY (roll_no) REFERENCES students (roll_no)
                )''')
    conn.commit()
    conn.close()
# ============= DATABASE FUNCTIONS =============
def add_student(roll_no, name, department):
    conn = sqlite3.connect("attendance_system.db")
    c = conn.cursor()
    try:
        c.execute("INSERT INTO students (roll_no, name, department) VALUES (?, ?, ?)",
                  (roll_no, name, department))
        conn.commit()
        messagebox.showinfo("Success", "Student added successfully!")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Roll number already exists!")
    conn.close()
def get_students():
    conn = sqlite3.connect("attendance_system.db")
    c = conn.cursor()
    c.execute("SELECT roll_no, name, department FROM students ORDER BY roll_no")
    data = c.fetchall()
    conn.close()
    return data
def delete_student(roll_no):
    conn = sqlite3.connect("attendance_system.db")
    c = conn.cursor()
    # Delete related attendance first
    c.execute("DELETE FROM attendance WHERE roll_no=?", (roll_no,))
    # Delete the student
    c.execute("DELETE FROM students WHERE roll_no=?", (roll_no,))
    conn.commit()
    conn.close()
def mark_attendance(roll_no, status, date_str):
    conn = sqlite3.connect("attendance_system.db")
    c = conn.cursor()
    c.execute("SELECT * FROM attendance WHERE roll_no=? AND date=?", (roll_no, date_str))
    if c.fetchone():
        messagebox.showwarning("Warning", f"Attendance already marked for Roll No {roll_no} on {date_str}.")
    else:
        c.execute("INSERT INTO attendance (roll_no, date, status) VALUES (?, ?, ?)", (roll_no, date_str, status))
        conn.commit()
    conn.close()
def get_attendance_records():
    conn = sqlite3.connect("attendance_system.db")
    c = conn.cursor()
    c.execute('''SELECT students.roll_no, students.name, students.department, attendance.date, attendance.status
                 FROM attendance
                 JOIN students ON students.roll_no = attendance.roll_no
                 ORDER BY attendance.date DESC''')
    data = c.fetchall()
    conn.close()
    return data
def delete_attendance_record(roll_no, date_str):
    conn = sqlite3.connect("attendance_system.db")
    c = conn.cursor()
    c.execute("DELETE FROM attendance WHERE roll_no=? AND date=?", (roll_no, date_str))
    conn.commit()
    conn.close()
def update_attendance_status(roll_no, date_str, new_status):
    conn = sqlite3.connect("attendance_system.db")
    c = conn.cursor()
    c.execute("UPDATE attendance SET status=? WHERE roll_no=? AND date=?", (new_status, roll_no, date_str))
    conn.commit()
    conn.close()
# ============= MAIN APPLICATION =============
class AttendanceSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Attendance Management System")
        self.root.geometry("950x650")
        self.main_menu()
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    # ---------- MAIN MENU ----------
    def main_menu(self):
        self.clear_screen()
        tk.Label(self.root, text="Attendance Management System", font=("Arial", 24, "bold")).pack(pady=40)
        tk.Button(self.root, text="➕ Register Student", width=30, height=2, bg="#9fe8a3",
                  command=self.add_student_screen).pack(pady=10)
        tk.Button(self.root, text="🧑‍🎓 Manage Students", width=30, height=2, bg="#d0a9f5",
                  command=self.manage_students_screen).pack(pady=10)
        tk.Button(self.root, text="🗓️ Mark Attendance", width=30, height=2, bg="#8ac6d1",
                  command=self.mark_attendance_screen).pack(pady=10)
        tk.Button(self.root, text="📋 View & Manage Records", width=30, height=2, bg="#f8e287",
                  command=self.view_records_screen).pack(pady=10)
        tk.Button(self.root, text="❌ Exit", width=30, height=2, bg="#f58b8b", command=self.root.quit).pack(pady=10)
    # ---------- ADD STUDENT ----------
    def add_student_screen(self):
        self.clear_screen()
        tk.Label(self.root, text="Register New Student", font=("Arial", 20, "bold")).pack(pady=20)
        tk.Label(self.root, text="Roll No:").pack()
        roll_entry = tk.Entry(self.root, width=40)
        roll_entry.pack(pady=5)
        tk.Label(self.root, text="Name:").pack()
        name_entry = tk.Entry(self.root, width=40)
        name_entry.pack(pady=5)
        tk.Label(self.root, text="Department:").pack()
        dept_entry = tk.Entry(self.root, width=40)
        dept_entry.pack(pady=5)
        def save_student():
            roll = roll_entry.get().strip()
            name = name_entry.get().strip()
            dept = dept_entry.get().strip()
            if not roll or not name or not dept:
                messagebox.showerror("Error", "All fields are required.")
                return
            add_student(roll, name, dept)
            self.main_menu()
        tk.Button(self.root, text="Save", bg="lightgreen", command=save_student).pack(pady=10)
        tk.Button(self.root, text="Back", bg="lightgray", command=self.main_menu).pack()
    # ---------- MANAGE STUDENTS ----------
    def manage_students_screen(self):
        self.clear_screen()
        tk.Label(self.root, text="Manage Students", font=("Arial", 20, "bold")).pack(pady=20)
        students = get_students()
        if not students:
            tk.Label(self.root, text="No students found.", font=("Arial", 14)).pack(pady=20)
            tk.Button(self.root, text="Back", bg="lightgray", command=self.main_menu).pack()
            return
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tree = ttk.Treeview(frame, columns=("Roll", "Name", "Dept"), show="headings")
        tree.heading("Roll", text="Roll No")
        tree.heading("Name", text="Name")
        tree.heading("Dept", text="Department")
        tree.column("Roll", width=120)
        tree.column("Name", width=200)
        tree.column("Dept", width=150)
        for student in students:
            tree.insert("", tk.END, values=student)
        tree.pack(pady=10, fill="both", expand=True)
        def delete_selected_student():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Warning", "Please select a student to delete.")
                return
            data = tree.item(selected)["values"]
            roll = data[0]
            confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete Roll No {roll}?")
            if confirm:
                delete_student(roll)
                messagebox.showinfo("Deleted", f"Student {roll} deleted successfully.")
                self.manage_students_screen()
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="🗑 Delete Selected", bg="#ff6961", fg="white", command=delete_selected_student).pack(side="left", padx=10)
        tk.Button(btn_frame, text="⬅ Back", bg="lightgray", command=self.main_menu).pack(side="left", padx=10)
    # ---------- MARK ATTENDANCE ----------
    def mark_attendance_screen(self):
        self.clear_screen()
        tk.Label(self.root, text="Mark Attendance", font=("Arial", 20, "bold")).pack(pady=20)
        date_str = datetime.now().strftime("%Y-%m-%d")
        tk.Label(self.root, text=f"Today's Date: {date_str}", font=("Arial", 14, "italic")).pack(pady=5)
        students = get_students()
        if not students:
            tk.Label(self.root, text="No students found. Please register students first.", font=("Arial", 14)).pack(pady=20)
            tk.Button(self.root, text="Back", bg="lightgray", command=self.main_menu).pack()
            return
        frame = tk.Frame(self.root)
        frame.pack(pady=10)
        for roll, name, dept in students:
            s_frame = tk.Frame(frame, bd=1, relief="solid", padx=10, pady=5)
            s_frame.pack(fill="x", pady=5, padx=10)
            tk.Label(s_frame, text=f"{roll} - {name} ({dept})", font=("Arial", 12, "bold")).pack(side="left", padx=10)
            tk.Button(s_frame, text="Present", bg="lightgreen",
                      command=lambda r=roll: mark_attendance(r, "Present", date_str)).pack(side="left", padx=5)
            tk.Button(s_frame, text="Absent", bg="salmon",
                      command=lambda r=roll: mark_attendance(r, "Absent", date_str)).pack(side="left", padx=5)
        tk.Button(self.root, text="Back", bg="lightgray", command=self.main_menu).pack(pady=20)
    # ---------- VIEW & MANAGE RECORDS ----------
    def view_records_screen(self):
        self.clear_screen()
        tk.Label(self.root, text="Attendance Records", font=("Arial", 20, "bold")).pack(pady=20)
        records = get_attendance_records()
        if not records:
            tk.Label(self.root, text="No attendance records available.", font=("Arial", 14)).pack(pady=20)
            tk.Button(self.root, text="Back", bg="lightgray", command=self.main_menu).pack()
            return
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        tree = ttk.Treeview(frame, columns=("Roll", "Name", "Dept", "Date", "Status"), show="headings")
        tree.heading("Roll", text="Roll No")
        tree.heading("Name", text="Name")
        tree.heading("Dept", text="Department")
        tree.heading("Date", text="Date")
        tree.heading("Status", text="Status")
        tree.column("Roll", width=100)
        tree.column("Name", width=180)
        tree.column("Dept", width=120)
        tree.column("Date", width=120)
        tree.column("Status", width=100)
        for rec in records:
            tree.insert("", tk.END, values=rec)
        tree.pack(pady=10, fill="both", expand=True)
        # Buttons Below Table
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=20)
        def delete_selected():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Warning", "Please select a record to delete.")
                return
            data = tree.item(selected)["values"]
            roll, _, _, date_str, _ = data
            delete_attendance_record(roll, date_str)
            messagebox.showinfo("Deleted", f"Deleted record for Roll No {roll} on {date_str}")
            self.view_records_screen()
        def toggle_status():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Warning", "Please select a record to update.")
                return
            data = tree.item(selected)["values"]
            roll, _, _, date_str, current_status = data
            new_status = "Absent" if current_status == "Present" else "Present"
            update_attendance_status(roll, date_str, new_status)
            messagebox.showinfo("Updated", f"Status changed to {new_status} for Roll No {roll} on {date_str}")
            self.view_records_screen()
        def download_csv():
            file_path = filedialog.asksaveasfilename(defaultextension=".csv",
                                                     filetypes=[("CSV files", "*.csv")],
                                                     title="Save Attendance Data")
            if not file_path:
                return
            with open(file_path, mode="w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Roll No", "Name", "Department", "Date", "Status"])
                for rec in get_attendance_records():
                    writer.writerow(rec)
            messagebox.showinfo("Success", f"Attendance data saved to {file_path}")
        tk.Button(btn_frame, text="🗑 Delete Selected", bg="#ff6961", fg="white", command=delete_selected).pack(side="left", padx=10)
        tk.Button(btn_frame, text="🔁 Change Status", bg="#6fa8dc", fg="white", command=toggle_status).pack(side="left", padx=10)
        tk.Button(btn_frame, text="⬇ Download CSV", bg="#77dd77", fg="white", command=download_csv).pack(side="left", padx=10)
        tk.Button(btn_frame, text="⬅ Back", bg="lightgray", command=self.main_menu).pack(side="left", padx=10)
# ============= MAIN EXECUTION =============
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = AttendanceSystem(root)
    root.mainloop()
