# 💰 SmartExpense Tracker — Setup Guide

## Step-by-Step: VS Code la Run Panna

### Step 1 — Folder Open Pannu
VS Code la `File → Open Folder` → `smart_expense_tracker` folder select pannu

### Step 2 — Terminal Open Pannu
`Terminal → New Terminal` (or Ctrl + `)

### Step 3 — Virtual Environment Create Pannu
```bash
python -m venv venv
```

### Step 4 — Activate Pannu
**Windows:**
```bash
venv\Scripts\activate
```
**Mac/Linux:**
```bash
source venv/bin/activate
```
After activating, terminal la `(venv)` prefix varum ✅

### Step 5 — Django Install Pannu
```bash
pip install -r requirements.txt
```

### Step 6 — Database Setup Pannu
```bash
python manage.py migrate
```

### Step 7 — Admin User Create Pannu (Optional)
```bash
python manage.py createsuperuser
```

### Step 8 — Server Start Pannu 🚀
```bash
python manage.py runserver
```

### Step 9 — Browser la Open Pannu
```
http://127.0.0.1:8000/
```

---

## Project Structure
```
smart_expense_tracker/
├── manage.py
├── requirements.txt
├── smart_expense/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── expenses/
│   ├── models.py        ← Expense model
│   ├── views.py         ← All logic
│   ├── forms.py         ← Forms
│   ├── urls.py          ← Routes
│   ├── migrations/
│   └── templates/expenses/
│       ├── login.html
│       ├── signup.html
│       ├── dashboard.html
│       ├── expense_list.html
│       ├── expense_form.html
│       └── confirm_delete.html
└── templates/
    └── base.html        ← Sidebar layout
```

## Features
- ✅ User Signup / Login / Logout
- ✅ Add, Edit, Delete Expenses
- ✅ Smart Category Auto-Prediction (Uber→Travel, Pizza→Food etc.)
- ✅ Filter by Today / This Week / This Month
- ✅ Category & Search Filter
- ✅ Dashboard with Pie Chart + Bar Chart
- ✅ Export to CSV
- ✅ Responsive Design (Bootstrap 5)
