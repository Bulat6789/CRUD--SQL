import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2

# Подключение к базе данных
conn = psycopg2.connect(
    dbname='postgres',
    user='superuser_',
    password='PRIMERONALDO2008',
    host='localhost',
    port='5432'
)
cur = conn.cursor()

# ---------- Утилита ----------
def run_query(query, params=()):
    try:
        cur.execute(query, params)
        conn.commit()
        return cur.fetchall() if cur.description else None
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))
        conn.rollback()
        return []

# ---------- UI: Универсальный CRUD ----------
class CRUDFrame(tk.Frame):
    def __init__(self, master, table_name, columns, procedures):
        super().__init__(master)
        self.table = table_name
        self.columns = columns
        self.procs = procedures

        self.tree = ttk.Treeview(self, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.pack(fill=tk.X)

        form = tk.Frame(self)
        form.pack()
        self.entries = {}
        for i, col in enumerate(columns[1:]):
            tk.Label(form, text=col).grid(row=i, column=0)
            entry = tk.Entry(form)
            entry.grid(row=i, column=1)
            self.entries[col] = entry

        btns = tk.Frame(self)
        btns.pack(pady=5)
        tk.Button(btns, text="Добавить", command=self.create).pack(side=tk.LEFT, padx=5)
        tk.Button(btns, text="Обновить", command=self.update).pack(side=tk.LEFT, padx=5)
        tk.Button(btns, text="Удалить", command=self.delete).pack(side=tk.LEFT, padx=5)

        self.load()

    def load(self):
        self.tree.delete(*self.tree.get_children())
        rows = run_query(f"SELECT * FROM {self.table} WHERE deleted_at IS NULL ORDER BY 1")
        for row in rows:
            self.tree.insert('', 'end', values=row)

    def get_values(self):
        return [self.entries[col].get() or None for col in self.columns[1:]]

    def create(self):
        run_query(f"CALL {self.procs['create']}(" + ','.join(['%s'] * len(self.columns[1:])) + ")", self.get_values())
        self.load()

    def update(self):
        item = self.tree.focus()
        if not item:
            return
        record_id = self.tree.item(item)['values'][0]
        values = [record_id] + self.get_values()
        run_query(f"CALL {self.procs['update']}(" + ','.join(['%s'] * len(values)) + ")", values)
        self.load()

    def delete(self):
        item = self.tree.focus()
        if not item:
            return
        record_id = self.tree.item(item)['values'][0]
        run_query(f"CALL {self.procs['delete']}(%s)", (record_id,))
        self.load()

# ---------- Конфигурация ----------
tables_config = {
    "teachers": {
        "id_column": "teacher_id",
        "columns": ["last_name", "first_name", "patronymic"],
        "procedures": {
            "create": "teachers_create",
            "update": "teachers_update",
            "delete": "teachers_delete"
        }
    },
    "plans": {
        "columns": ["plan_id", "teacher_id", "year", "activity_type", "status"],
        "procedures": {
            "create": "plans_create",
            "update": "plans_update",
            "delete": "plans_delete"
        }
    },
    "publications": {
        "columns": ["publication_id", "plan_id", "title",
        "type_id", "publisher_id", "publication_date"],
        "procedures": {
            "create": "publications_create",
            "update": "publications_update",
            "delete": "publications_delete"
        }
    },
    "publishers": {
        "columns": ["publisher_id", "name", "city", "country", "contact"],
        "procedures": {
            "create": "publishers_create",
            "update": "publishers_update",
            "delete": "publishers_delete"
        }
    },
    "publication_types": {
        "columns": ["type_id", "name"],
        "procedures": {
            "create": "publication_types_create",
            "update": "publication_types_update",
            "delete": "publication_types_delete"
        }
    }
}



# ---------- Приложение ----------
root = tk.Tk()
root.title("Универсальный CRUD интерфейс")

notebook = ttk.Notebook(root)
notebook.pack(fill=tk.BOTH, expand=True)

for tbl, cfg in tables_config.items():
    frame = CRUDFrame(notebook, tbl, cfg["columns"], cfg["procedures"])
    notebook.add(frame, text=tbl.capitalize())

root.mainloop()
