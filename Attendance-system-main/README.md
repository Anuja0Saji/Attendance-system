# 🎓 UniAttend — Cloud-Based Attendance Management System

**Stack:** Django · MySQL · HTML/CSS/JS · Chart.js

---

## 📁 Project Structure

```
attendance_system/
├── attendance_project/         # Django project config
│   ├── settings.py             # Settings (DB, apps, static)
│   ├── urls.py                 # Root URL config
│   └── wsgi.py
├── attendance_app/             # Main application
│   ├── models.py               # DB models
│   ├── views.py                # Page & API views
│   ├── forms.py                # Django forms
│   ├── admin.py                # Admin panel config
│   ├── urls.py                 # App URL routes
│   ├── templates/attendance_app/
│   │   ├── base.html           # Sidebar layout
│   │   ├── login.html
│   │   ├── dashboard.html      # Real-time dashboard
│   │   ├── mark_attendance.html
│   │   ├── students.html
│   │   ├── student_detail.html
│   │   ├── student_form.html
│   │   ├── courses.html
│   │   ├── course_form.html
│   │   └── report.html
│   ├── static/attendance_app/
│   │   ├── css/main.css        # Full custom stylesheet
│   │   └── js/main.js          # Live clock, alerts
│   └── management/commands/
│       └── seed_demo_data.py   # Demo data seeder
├── requirements.txt
└── manage.py
```

---

## ⚙️ Setup Instructions

### 1. Install Python dependencies

```bash
cd attendance_system
pip install -r requirements.txt
```

> **Note:** `mysqlclient` requires MySQL dev headers.
> - **Ubuntu/Debian:** `sudo apt install libmysqlclient-dev python3-dev`
> - **macOS:** `brew install mysql-client`
> - **Windows:** Use `pip install mysqlclient` (pre-built wheels available)

### 2. Create MySQL Database

```sql
-- Run in MySQL shell
CREATE DATABASE attendance_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'attendance_user'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON attendance_db.* TO 'attendance_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. Configure Database in `settings.py`

Edit `attendance_project/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'attendance_db',
        'USER': 'root',          # your MySQL user
        'PASSWORD': 'yourpassword',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 4. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Seed Demo Data

```bash
python manage.py seed_demo_data
```

This creates:
- Admin user: `admin` / `admin123`
- 5 departments, 16 students, 5 courses
- 7 days of attendance records

### 6. Run the Server

```bash
python manage.py runserver
```

Open: **http://127.0.0.1:8000**

---

## 🔑 Default Login

| Username | Password | Role          |
|----------|----------|---------------|
| `admin`  | `admin123` | Administrator |

---

## 📊 Database Models (DBMS Schema)

| Model               | Key Fields                                              |
|---------------------|---------------------------------------------------------|
| `Department`        | code, name                                              |
| `Student`           | student_id, first_name, last_name, email, department    |
| `Course`            | code, name, department, instructor, schedule            |
| `Enrollment`        | student → course (many-to-many via junction table)      |
| `AttendanceSession` | course, date, start_time, end_time                      |
| `AttendanceRecord`  | session, student, status (present/absent/late/excused)  |

---

## 🌐 URL Routes

| URL                      | View                  | Description              |
|--------------------------|-----------------------|--------------------------|
| `/`                      | login_view            | Login page               |
| `/dashboard/`            | dashboard             | Real-time dashboard      |
| `/students/`             | student_list          | Student listing          |
| `/students/add/`         | student_add           | Add new student          |
| `/students/<id>/`        | student_detail        | Student profile          |
| `/courses/`              | course_list           | Course cards             |
| `/attendance/mark/`      | attendance_mark       | Mark attendance          |
| `/attendance/report/`    | attendance_report     | Reports + CSV export     |
| `/api/stats/`            | api_dashboard_stats   | JSON live stats          |
| `/admin/`                | Django Admin          | Full admin panel         |

---

## ✨ Features

- 🔐 Login/logout with role-based access (admin vs instructor)
- 📊 Real-time dashboard with live clock, weekly chart, low-attendance alerts
- ✅ One-click bulk attendance marking with Present/Late/Absent toggles
- 🎓 Student profiles with attendance % and history
- 📚 Course management with scheduling info
- 📄 Attendance reports with date/course filters + CSV export
- 🗄️ Full Django Admin panel for power users
- 🌱 Demo data seeder for instant testing
