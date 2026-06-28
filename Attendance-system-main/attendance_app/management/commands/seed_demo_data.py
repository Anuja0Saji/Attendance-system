"""
Management command: python manage.py seed_demo_data
Creates demo departments, students, courses, and attendance records.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from attendance_app.models import Department, Student, Course, Enrollment, AttendanceSession, AttendanceRecord
from datetime import date, time, timedelta
import random


class Command(BaseCommand):
    help = 'Seed the database with demo data'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding demo data...')

        # Admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@university.edu', 'admin123')
            self.stdout.write('  ✓ Admin user created (admin / admin123)')

        # Departments
        depts = [
            ('CS',   'Computer Science'),
            ('MATH', 'Mathematics'),
            ('PHY',  'Physics'),
            ('ENG',  'Engineering'),
            ('BIO',  'Biology'),
        ]
        dept_objs = {}
        for code, name in depts:
            d, _ = Department.objects.get_or_create(code=code, defaults={'name': name})
            dept_objs[code] = d
        self.stdout.write(f'  ✓ {len(depts)} departments')

        # Students
        names = [
            ('Aria', 'Patel', 'CS'), ('Marcus', 'Chen', 'MATH'),
            ('Sophie', 'Müller', 'ENG'), ('Raj', 'Iyer', 'PHY'),
            ('Lena', 'Kowalski', 'BIO'), ('Omar', 'Khalil', 'CS'),
            ('Yuki', 'Tanaka', 'MATH'), ('Nina', 'Santos', 'ENG'),
            ('James', 'Kim', 'CS'), ('Priya', 'Nair', 'BIO'),
            ('Felix', 'Brown', 'PHY'), ('Amara', 'Diallo', 'CS'),
            ('Luca', 'Marino', 'MATH'), ('Zara', 'Walsh', 'ENG'),
            ('David', 'Park', 'CS'), ('Sara', 'Ahmed', 'PHY'),
        ]
        student_objs = []
        for i, (fn, ln, dept_code) in enumerate(names, 1):
            s, _ = Student.objects.get_or_create(
                student_id=f'STU-2024-{i:04d}',
                defaults={
                    'first_name': fn, 'last_name': ln,
                    'email': f'{fn.lower()}.{ln.lower().replace("ü","u").replace("ó","o")}@university.edu',
                    'department': dept_objs[dept_code],
                    'year_of_study': random.randint(1, 4),
                }
            )
            student_objs.append(s)
        self.stdout.write(f'  ✓ {len(names)} students')

        # Courses
        admin = User.objects.get(username='admin')
        courses_data = [
            ('CS301',   'Data Structures',      'CS',   3, 'Mon,Wed,Fri', '08:00-09:30', 'Hall A-12'),
            ('MATH201', 'Calculus II',           'MATH', 4, 'Tue,Thu',     '09:45-11:15', 'Hall B-05'),
            ('ENG105',  'Technical Writing',     'ENG',  2, 'Mon,Wed',     '11:30-13:00', 'Lab C-03'),
            ('PHY202',  'Quantum Physics',       'PHY',  3, 'Tue,Thu',     '13:30-15:00', 'Hall D-08'),
            ('BIO110',  'Cell Biology',          'BIO',  3, 'Mon,Wed,Fri', '15:15-16:45', 'Lab E-01'),
        ]
        course_objs = []
        for code, name, dept, credits, days, sched, room in courses_data:
            c, _ = Course.objects.get_or_create(
                code=code,
                defaults={
                    'name': name, 'department': dept_objs[dept],
                    'instructor': admin, 'credits': credits,
                    'schedule_days': days, 'schedule_time': sched,
                    'room': room, 'semester': 'Fall 2025',
                }
            )
            course_objs.append(c)
        self.stdout.write(f'  ✓ {len(courses_data)} courses')

        # Enroll students
        for student in student_objs:
            for course in random.sample(course_objs, k=random.randint(2, 4)):
                Enrollment.objects.get_or_create(student=student, course=course)

        # Attendance records for last 7 days
        today = date.today()
        status_choices = ['present', 'present', 'present', 'present', 'late', 'absent']
        sessions_created = 0
        records_created = 0

        for days_ago in range(6, -1, -1):
            d = today - timedelta(days=days_ago)
            for course in course_objs:
                session, created = AttendanceSession.objects.get_or_create(
                    course=course, date=d,
                    defaults={
                        'start_time': time(9, 0),
                        'end_time': time(10, 30),
                        'created_by': admin
                    }
                )
                if created:
                    sessions_created += 1
                enrollments = Enrollment.objects.filter(course=course)
                for enr in enrollments:
                    rec, created = AttendanceRecord.objects.get_or_create(
                        session=session, student=enr.student,
                        defaults={
                            'status': random.choice(status_choices),
                            'marked_by': admin,
                        }
                    )
                    if created:
                        records_created += 1

        self.stdout.write(f'  ✓ {sessions_created} sessions, {records_created} attendance records')
        self.stdout.write(self.style.SUCCESS('\n✅ Demo data seeded successfully!'))
        self.stdout.write('   Login: admin / admin123')
