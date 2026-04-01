import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2

class CMPSApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CMPS Transactions GUI")
        self.geometry("900x700")

        self.conn = psycopg2.connect(
            dbname="cmps",
            user="postgres",
            password="Olly2004",  
            host="localhost",
            port="5432"
        )

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill='both')

        # Build all transaction tabs A–I
        self.build_add_student_tab()            
        self.build_add_exam_tab()               
        self.build_delete_student_tab()         
        self.build_delete_exam_tab()            
        self.build_insert_exam_entry_tab()      
        self.build_update_grade_tab()           
        self.build_show_timetable_tab()         
        self.build_show_all_results_tab()       
        self.build_show_results_for_exam_tab()  

    def build_add_student_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Add Student (A)")

        labels = ["Student No:", "Name:", "Email:"]
        entries = []
        for label in labels:
            tk.Label(frame, text=label).pack(pady=5)
            entry = tk.Entry(frame)
            entry.pack()
            entries.append(entry)

        def add_student():
            sno, name, email = [e.get() for e in entries]
            try:
                cur = self.conn.cursor()
                cur.execute(
                    "INSERT INTO student (sno, sname, semail) VALUES (%s, %s, %s)",
                    (sno, name, email)
                )
                self.conn.commit()
                messagebox.showinfo("Success", f"Student {sno} added.")
            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Add Student", command=add_student).pack(pady=10)

    def build_add_exam_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Add Exam (B)")

        labels = ["Exam Code (4 chars):", "Title:", "Location:", "Date (YYYY-MM-DD):", "Time (HH:MM):"]
        entries = []
        for label in labels:
            tk.Label(frame, text=label).pack(pady=5)
            entry = tk.Entry(frame)
            entry.pack()
            entries.append(entry)

        def add_exam():
            excode, title, location, date, time = [e.get() for e in entries]
            try:
                cur = self.conn.cursor()
                cur.execute("""
                    INSERT INTO exam (excode, extitle, exlocation, exdate, extime)
                    VALUES (%s, %s, %s, %s, %s)
                """, (excode, title, location, date, time))
                self.conn.commit()
                messagebox.showinfo("Success", f"Exam {excode} added.")
            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Add Exam", command=add_exam).pack(pady=10)

    def build_delete_student_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Delete Student (C)")

        tk.Label(frame, text="Student No:").pack(pady=5)
        sno_entry = tk.Entry(frame)
        sno_entry.pack()

        def delete_student():
            sno = sno_entry.get()
            if not sno.isdigit():
                messagebox.showerror("Error", "Please enter a valid student number.")
                return
            try:
                cur = self.conn.cursor()
                cur.execute("""
                    INSERT INTO cancel (eno, excode, sno, cdate, cuser)
                    SELECT eno, excode, sno, CURRENT_TIMESTAMP, 'admin'
                    FROM entry
                    WHERE sno = %s
                """, (sno,))
                cur.execute("DELETE FROM entry WHERE sno = %s", (sno,))
                cur.execute("DELETE FROM student WHERE sno = %s", (sno,))
                self.conn.commit()
                messagebox.showinfo("Success", f"Student {sno} and entries cancelled/deleted.")
            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Delete Student", command=delete_student).pack(pady=10)

    def build_delete_exam_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Delete Exam (D)")

        tk.Label(frame, text="Exam Code:").pack(pady=5)
        excode_entry = tk.Entry(frame)
        excode_entry.pack()

        def delete_exam():
            excode = excode_entry.get()
            try:
                cur = self.conn.cursor()
                cur.execute("SELECT COUNT(*) FROM entry WHERE excode = %s", (excode,))
                count = cur.fetchone()[0]
                if count == 0:
                    cur.execute("DELETE FROM exam WHERE excode = %s", (excode,))
                    self.conn.commit()
                    messagebox.showinfo("Success", f"Exam {excode} deleted.")
                else:
                    messagebox.showwarning("Warning", f"Cannot delete exam {excode}; active entries exist.")
            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Delete Exam", command=delete_exam).pack(pady=10)

    def build_insert_exam_entry_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Insert Exam Entry (E)")

        labels = ["Entry No:", "Exam Code:", "Student No:"]
        entries = []
        for label in labels:
            tk.Label(frame, text=label).pack(pady=5)
            entry = tk.Entry(frame)
            entry.pack()
            entries.append(entry)

        def insert_entry():
            eno, excode, sno = [e.get() for e in entries]
            try:
                cur = self.conn.cursor()
                cur.execute("SELECT 1 FROM entry WHERE excode = %s AND sno = %s", (excode, sno))
                if cur.fetchone():
                    messagebox.showerror("Error", "Student already registered for this exam.")
                    return
                cur.execute("SELECT exdate FROM exam WHERE excode = %s", (excode,))
                exam_date = cur.fetchone()
                if not exam_date:
                    messagebox.showerror("Error", "Exam does not exist.")
                    return
                cur.execute("""
                    SELECT 1 FROM entry e
                    JOIN exam ex ON e.excode = ex.excode
                    WHERE e.sno = %s AND ex.exdate = %s
                """, (sno, exam_date[0]))
                if cur.fetchone():
                    messagebox.showerror("Error", "Student already has an exam on this date.")
                    return
                cur.execute("INSERT INTO entry (eno, excode, sno, egrade) VALUES (%s, %s, %s, NULL)",
                            (eno, excode, sno))
                self.conn.commit()
                messagebox.showinfo("Success", f"Entry {eno} added.")
            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Insert Entry", command=insert_entry).pack(pady=10)

    def build_update_grade_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Update Grade (F)")

        labels = ["Entry No:", "New Grade:"]
        entries = []
        for label in labels:
            tk.Label(frame, text=label).pack(pady=5)
            entry = tk.Entry(frame)
            entry.pack()
            entries.append(entry)

        def update_grade():
            eno, grade = entries[0].get(), entries[1].get()
            try:
                cur = self.conn.cursor()
                cur.execute("UPDATE entry SET egrade = %s WHERE eno = %s", (grade, eno))
                if cur.rowcount == 0:
                    messagebox.showwarning("Warning", "No entry found.")
                else:
                    self.conn.commit()
                    messagebox.showinfo("Success", f"Entry {eno} updated with grade {grade}.")
            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Update Grade", command=update_grade).pack(pady=10)

    def build_show_timetable_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Show Timetable (G)")

        tk.Label(frame, text="Student No:").pack(pady=5)
        sno_entry = tk.Entry(frame)
        sno_entry.pack()

        text = tk.Text(frame, height=15)
        text.pack()

        def show_timetable():
            sno = sno_entry.get()
            try:
                cur = self.conn.cursor()
                cur.execute("""
                    SELECT s.sname, e.exlocation, e.excode, e.extitle, e.exdate, e.extime
                    FROM student s
                    JOIN entry en ON s.sno = en.sno
                    JOIN exam e ON en.excode = e.excode
                    WHERE s.sno = %s
                    ORDER BY e.exdate, e.extime
                """, (sno,))
                rows = cur.fetchall()
                text.delete("1.0", tk.END)
                for row in rows:
                    text.insert(tk.END, f"{row}\n")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Show Timetable", command=show_timetable).pack(pady=10)

    def build_show_all_results_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Show All Results (H)")

        text = tk.Text(frame, height=20)
        text.pack()

        def show_all_results():
            try:
                cur = self.conn.cursor()
                cur.execute("""
                    SELECT e.excode, e.extitle, s.sname,
                    CASE
                        WHEN en.egrade IS NULL THEN 'Not taken'
                        WHEN en.egrade >= 70 THEN 'Distinction'
                        WHEN en.egrade >= 50 THEN 'Pass'
                        ELSE 'Fail'
                    END AS result
                    FROM entry en
                    JOIN exam e ON en.excode = e.excode
                    JOIN student s ON en.sno = s.sno
                    ORDER BY e.excode, s.sname
                """)
                rows = cur.fetchall()
                text.delete("1.0", tk.END)
                for row in rows:
                    text.insert(tk.END, f"{row}\n")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Show Results", command=show_all_results).pack(pady=10)

    def build_show_results_for_exam_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Results by Exam (I)")

        tk.Label(frame, text="Exam Code:").pack(pady=5)
        excode_entry = tk.Entry(frame)
        excode_entry.pack()

        text = tk.Text(frame, height=15)
        text.pack()

        def show_results_for_exam():
            excode = excode_entry.get()
            try:
                cur = self.conn.cursor()
                cur.execute("""
                    SELECT e.excode, e.extitle, s.sname,
                    CASE
                        WHEN en.egrade IS NULL THEN 'Not taken'
                        WHEN en.egrade >= 70 THEN 'Distinction'
                        WHEN en.egrade >= 50 THEN 'Pass'
                        ELSE 'Fail'
                    END AS result
                    FROM entry en
                    JOIN exam e ON en.excode = e.excode
                    JOIN student s ON en.sno = s.sno
                    WHERE e.excode = %s
                    ORDER BY s.sname
                """, (excode,))
                rows = cur.fetchall()
                text.delete("1.0", tk.END)
                for row in rows:
                    text.insert(tk.END, f"{row}\n")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(frame, text="Show Results", command=show_results_for_exam).pack(pady=10)

if __name__ == "__main__":
    app = CMPSApp()
    app.mainloop()
