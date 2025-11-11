import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import mysql.connector
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# Try to import DateEntry from tkcalendar; if missing, fall back to a plain Entry
try:
    from tkcalendar import DateEntry
except Exception:
    DateEntry = None

# --- EDIT THESE DATABASE CREDENTIALS ---
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Sumit7264#',      # <- put your MySQL password here
    'database': 'expensetracker'
}
# ---------------------------------------

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

class ExpenseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Expense Manager - Tkinter")
        self.geometry("1000x650")
        self.configure(bg='#f5f7fb')
        self.create_ui()
        self.load_expenses()

    def create_ui(self):
        # Configure button styles
        style = ttk.Style()
        style.configure('Accent.TButton', font=('Helvetica', 10))
        
        top = tk.Frame(self, bg='#2b7cff', height=60)
        top.pack(fill='x', side='top')
        tk.Label(top, text="Expense Manager", bg='#2b7cff', fg='white', font=('Helvetica',16,'bold')).pack(padx=20, pady=12, anchor='w')

        main = tk.Frame(self, bg='#f5f7fb')
        main.pack(fill='both', expand=True, padx=12, pady=12)

        left = tk.Frame(main, bg='#f5f7fb', width=320)
        left.pack(fill='y', side='left', padx=(0,12))

        right = tk.Frame(main, bg='#f5f7fb')
        right.pack(fill='both', expand=True, side='left')

        card = tk.Frame(left, bg='white', bd=1, relief='flat')
        card.pack(fill='x', pady=(0,10))
        tk.Label(card, text="Add Expense", bg='white', font=('Helvetica',12,'bold')).pack(padx=12, pady=(12,6), anchor='w')

        form = tk.Frame(card, bg='white')
        form.pack(padx=12, pady=6, fill='x')
        tk.Label(form, text="Category", bg='white').grid(row=0,column=0,sticky='w')
        self.cat_entry = ttk.Entry(form)
        self.cat_entry.grid(row=0,column=1,sticky='ew', padx=6, pady=4)
        tk.Label(form, text="Amount", bg='white').grid(row=1,column=0,sticky='w')
        self.amount_entry = ttk.Entry(form)
        self.amount_entry.grid(row=1,column=1,sticky='ew', padx=6, pady=4)
        tk.Label(form, text="Date", bg='white').grid(row=2,column=0,sticky='w')
        if DateEntry:
            # show a calendar date picker if tkcalendar is installed
            self.date_entry = DateEntry(form, date_pattern='yyyy-mm-dd')
        else:
            self.date_entry = ttk.Entry(form)
            self.date_entry.insert(0, datetime.today().strftime('%Y-%m-%d'))
        self.date_entry.grid(row=2,column=1,sticky='ew', padx=6, pady=4)
        tk.Label(form, text="Description", bg='white').grid(row=3,column=0,sticky='w')
        self.desc_entry = ttk.Entry(form)
        self.desc_entry.grid(row=3,column=1,sticky='ew', padx=6, pady=4)
        form.columnconfigure(1, weight=1)

        add_btn = ttk.Button(card, text="Add Expense", command=self.add_expense)
        add_btn.pack(padx=12, pady=(6,12), fill='x')

        fcard = tk.Frame(left, bg='white', bd=1)
        fcard.pack(fill='x')
        tk.Label(fcard, text="Filters", bg='white', font=('Helvetica',10,'bold')).pack(padx=12, pady=(8,6), anchor='w')
        ffrm = tk.Frame(fcard, bg='white')
        ffrm.pack(padx=12, pady=6, fill='x')
        tk.Label(ffrm, text="From", bg='white').grid(row=0,column=0,sticky='w')
        self.from_entry = ttk.Entry(ffrm); self.from_entry.grid(row=0,column=1,padx=6)
        tk.Label(ffrm, text="To", bg='white').grid(row=1,column=0,sticky='w')
        self.to_entry = ttk.Entry(ffrm); self.to_entry.grid(row=1,column=1,padx=6)
        tk.Label(ffrm, text="Category", bg='white').grid(row=2,column=0,sticky='w')
        self.filter_cat = ttk.Entry(ffrm); self.filter_cat.grid(row=2,column=1,padx=6)
        ttk.Button(fcard, text="Apply Filters", command=self.load_expenses).pack(padx=12, pady=(6,8), fill='x')
        ttk.Button(fcard, text="Clear Filters", command=self.clear_filters).pack(padx=12, pady=(0,12), fill='x')

        charts_frame = tk.Frame(right, bg='#f5f7fb')
        charts_frame.pack(fill='x', pady=(0,8))

        self.fig = Figure(figsize=(8,4), dpi=100)
        # Create subplots with custom width ratios (bar chart : pie chart = 1:1)
        gs = self.fig.add_gridspec(1, 2, width_ratios=[1, 1])
        self.ax1 = self.fig.add_subplot(gs[0])
        self.ax2 = self.fig.add_subplot(gs[1])
        self.canvas = FigureCanvasTkAgg(self.fig, master=charts_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill='x', padx=6, pady=6)

        table_card = tk.Frame(right, bg='white', bd=1)
        table_card.pack(fill='both', expand=True)
        cols = ('date','category','amount','description','id')
        self.tree = ttk.Treeview(table_card, columns=cols, show='headings')
        self.tree.heading('date', text='Date'); self.tree.heading('category', text='Category')
        self.tree.heading('amount', text='Amount'); self.tree.heading('description', text='Description')
        self.tree.column('id', width=0, stretch=False)

        # toolbar above the table so it's always visible
        tb = tk.Frame(table_card, bg='white', bd=1, relief='groove')
        tb.pack(fill='x', padx=6, pady=(6,4))
        # Action buttons (use tk.Button with explicit colors so they are visible on all themes)
        edit_btn = tk.Button(tb, text='✎ Edit Selected', command=self.edit_selected,
                            bg='#2b7cff', fg='white', activebackground='#1a5fcc',
                            relief='flat', padx=8, pady=4, cursor='hand2')
        edit_btn.pack(side='left', padx=(0,6))

        delete_btn = tk.Button(tb, text='🗑 Delete Selected', command=self.delete_selected,
                              bg='#d9534f', fg='white', activebackground='#b5362f',
                              relief='flat', padx=8, pady=4, cursor='hand2')
        delete_btn.pack(side='left', padx=(0,6))

        # Keep refresh as ttk for a subtler appearance
        refresh_btn = ttk.Button(tb, text='⟳ Refresh', command=self.load_expenses)
        refresh_btn.pack(side='left')

        self.tree.pack(fill='both', expand=True, padx=6, pady=(4,6))
        self.tree.bind('<Button-3>', self.show_row_menu)
        # allow Delete key to remove selected expense
        self.tree.bind('<Delete>', self.delete_selected)
        # double-click to edit
        self.tree.bind('<Double-1>', self.edit_selected)
        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label='Edit', command=self.edit_selected)
        self.menu.add_command(label='Delete', command=self.delete_selected)

        

    def show_row_menu(self, event):
        iid = self.tree.identify_row(event.y)
        if iid:
            self.tree.selection_set(iid)
            self.menu.post(event.x_root, event.y_root)

    def clear_filters(self):
        self.from_entry.delete(0,'end'); self.to_entry.delete(0,'end'); self.filter_cat.delete(0,'end')
        self.load_expenses()

    def add_expense(self):
        cat = self.cat_entry.get().strip()
        amount = self.amount_entry.get().strip()
        date = self.date_entry.get().strip()
        desc = self.desc_entry.get().strip()
        if not cat or not amount or not date:
            messagebox.showwarning("Validation", "Category, Amount and Date are required.")
            return
        # validate date format YYYY-MM-DD
        try:
            datetime.strptime(date, '%Y-%m-%d')
        except Exception:
            messagebox.showwarning("Validation", "Date must be in YYYY-MM-DD format.")
            return
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO expenses (user_id, category, amount, exp_date, description) VALUES (%s,%s,%s,%s,%s)",
                        (1, cat, float(amount), date, desc))
            conn.commit()
            cur.close(); conn.close()
            self.cat_entry.delete(0,'end'); self.amount_entry.delete(0,'end'); self.desc_entry.delete(0,'end')
            messagebox.showinfo("Success", "Expense added!")
            self.load_expenses()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_selected(self, event=None):
        # event is optional so this can be called from a key binding or a button
        sel = self.tree.selection()
        if not sel: return
        item = self.tree.item(sel[0])
        eid = item['values'][4]
        if messagebox.askyesno("Confirm", "Delete selected expense?"):
            try:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute("DELETE FROM expenses WHERE expense_id = %s", (eid,))
                conn.commit()
                cur.close(); conn.close()
                self.load_expenses()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def edit_selected(self, event=None):
        # Open a small dialog to edit the selected expense
        sel = self.tree.selection()
        if not sel: return
        item = self.tree.item(sel[0])
        eid = item['values'][4]
        # current values in row: (exp_date, category, amount_str, desc, id)
        exp_date, category, amount_str, desc, _ = item['values']

        dlg = tk.Toplevel(self)
        dlg.title('Edit Expense')
        dlg.transient(self)
        dlg.grab_set()

        frm = tk.Frame(dlg, padx=12, pady=12)
        frm.pack(fill='both', expand=True)
        tk.Label(frm, text='Category').grid(row=0, column=0, sticky='w')
        cat_e = ttk.Entry(frm); cat_e.grid(row=0, column=1, sticky='ew', padx=6, pady=4)
        cat_e.insert(0, category)
        tk.Label(frm, text='Amount').grid(row=1, column=0, sticky='w')
        amt_e = ttk.Entry(frm); amt_e.grid(row=1, column=1, sticky='ew', padx=6, pady=4)
        amt_e.insert(0, amount_str)
        tk.Label(frm, text='Date (YYYY-MM-DD)').grid(row=2, column=0, sticky='w')
        if DateEntry:
            date_e = DateEntry(frm, date_pattern='yyyy-mm-dd')
            date_e.grid(row=2, column=1, sticky='ew', padx=6, pady=4)
            try:
                # try to set using the existing string date
                date_e.set_date(exp_date)
            except Exception:
                # ignore if parsing fails; user can pick a new date
                pass
        else:
            date_e = ttk.Entry(frm); date_e.grid(row=2, column=1, sticky='ew', padx=6, pady=4)
            date_e.insert(0, exp_date)
        tk.Label(frm, text='Description').grid(row=3, column=0, sticky='w')
        desc_e = ttk.Entry(frm); desc_e.grid(row=3, column=1, sticky='ew', padx=6, pady=4)
        desc_e.insert(0, desc)
        frm.columnconfigure(1, weight=1)

        btns = tk.Frame(frm)
        btns.grid(row=4, column=0, columnspan=2, pady=(8,0))

        def on_save():
            new_cat = cat_e.get().strip()
            new_amt = amt_e.get().strip()
            new_date = date_e.get().strip()
            new_desc = desc_e.get().strip()
            if not new_cat or not new_amt or not new_date:
                messagebox.showwarning('Validation', 'Category, Amount and Date are required.')
                return
            # validate date format YYYY-MM-DD
            try:
                datetime.strptime(new_date, '%Y-%m-%d')
            except Exception:
                messagebox.showwarning('Validation', 'Date must be in YYYY-MM-DD format.')
                return
            try:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute("UPDATE expenses SET category=%s, amount=%s, exp_date=%s, description=%s WHERE expense_id=%s",
                            (new_cat, float(new_amt), new_date, new_desc, eid))
                conn.commit()
                cur.close(); conn.close()
                dlg.destroy()
                self.load_expenses()
            except Exception as e:
                messagebox.showerror('Error', str(e))

        ttk.Button(btns, text='Save', command=on_save).pack(side='left', padx=(0,6))
        ttk.Button(btns, text='Cancel', command=dlg.destroy).pack(side='left')

    def load_expenses(self):
        from_date = self.from_entry.get().strip()
        to_date = self.to_entry.get().strip()
        cat = self.filter_cat.get().strip()
        sql = "SELECT expense_id, category, amount, DATE_FORMAT(exp_date, '%Y-%m-%d') as exp_date, description FROM expenses"
        clauses = []
        params = []
        if from_date: clauses.append("exp_date >= %s"); params.append(from_date)
        if to_date: clauses.append("exp_date <= %s"); params.append(to_date)
        if cat: clauses.append("category LIKE %s"); params.append('%'+cat+'%')
        if clauses: sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY exp_date ASC"  # chronological order for line chart trend
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute(sql, tuple(params))
            rows = cur.fetchall()
            cur.close(); conn.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            rows = []

        for r in self.tree.get_children(): self.tree.delete(r)
        monthly = {}
        catmap = {}
        for r in rows:
            eid, category, amount, exp_date, desc = r
            self.tree.insert('', 'end', values=(exp_date, category, f"{amount:.2f}", desc, eid))
            month = exp_date[:7]
            monthly[month] = monthly.get(month, 0) + float(amount)
            catmap[category] = catmap.get(category, 0) + float(amount)

        self.ax1.clear(); self.ax2.clear()
        months = sorted(monthly.keys())
        vals = [monthly[m] for m in months]
        if months:
            # Create a bar chart for monthly expenses
            bars = self.ax1.bar(months, vals,
                              color='#2b7cff',     # Blue color
                              alpha=0.7,           # Slight transparency
                              width=0.15)          # Very slim bars
            
            # Add value labels on top of each bar
            for bar in bars:
                height = bar.get_height()
                self.ax1.text(bar.get_x() + bar.get_width()/2., height,
                             f'${height:,.0f}',
                             ha='center', va='bottom')
            
            # Set title and labels
            self.ax1.set_title('Monthly Expenses', fontsize=12, pad=15)
            self.ax1.set_xlabel('Month', fontsize=10, labelpad=10)
            self.ax1.set_ylabel('Total Amount ($)', fontsize=10, labelpad=10)
            
            # Format y-axis with currency
            self.ax1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, p: f'${x:,.0f}'))
            
            # Add grid for better readability
            self.ax1.grid(True, axis='y', linestyle='--', alpha=0.3)
            # Rotate x-axis labels for better readability
            self.ax1.tick_params(axis='x', rotation=45)
            # Get x-axis labels and set their alignment
            for label in self.ax1.get_xticklabels():
                label.set_ha('right')
            # adjust layout to prevent label cutoff
            self.fig.tight_layout()
        cats = list(catmap.keys()); cvals = [catmap[c] for c in cats]
        if cats:
            self.ax2.pie(cvals, labels=cats, autopct='%1.1f%%')
            self.ax2.set_title('Category Breakdown')
        self.canvas.draw()

if __name__ == '__main__':
    try:
        import mysql.connector
    except Exception as e:
        print("Missing mysql-connector-python. Install with: pip install mysql-connector-python")
    app = ExpenseApp()
    app.mainloop()
