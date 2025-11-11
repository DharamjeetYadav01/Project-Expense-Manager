Expense Manager - Tkinter (Python) - MySQL backend
Generated: 2025-10-30T18:05:17.608850Z

Quick setup:
1. Install Python 3.8+
2. Install MySQL Server and create the database:
   mysql -u root -p < sql/create_db.sql
   mysql -u root -p < sql/sample_data.sql   # optional sample rows
3. Edit app.py DB_CONFIG section to set your MySQL user/password if needed.
4. Install Python requirements:
   pip install -r requirements.txt
5. Run the application:
   python app.py

Notes:
- The UI uses Tkinter and embeds Matplotlib charts.
- If matplotlib backend issues occur on some platforms, ensure 'tk' support is installed for your Python.
