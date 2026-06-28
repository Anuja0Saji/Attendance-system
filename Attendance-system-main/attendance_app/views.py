from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
from django.db.models import Count, Q, Avg
from django.views.decorators.http import require_POST
import json
import csv
from datetime import date, timedelta

from .models import (
    Student, Course, Department, Enrollment,
    AttendanceSession, AttendanceRecord
)
from .forms import (
    StudentForm, CourseForm, AttendanceSessionForm,
    BulkAttendanceForm, LoginForm
)


def is_admin(user):
    return user.is_staff or user.is_superuser


# ─── AUTH ──────────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data['username'],
            password=form.cleaned_data['password']
        )
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'attendance_app/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── DASHBOARD ─────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    today = date.today()
    total_students = Student.objects.filter(is_active=True).count()
    total_courses  = Course.objects.filter(is_active=True).count()

    # Today's sessions
    today_sessions = AttendanceSession.objects.filter(date=today).select_related('course')
    present_today  = AttendanceRecord.objects.filter(
        session__date=today, status__in=['present', 'late']
    ).values('student').distinct().count()
    absent_today   = AttendanceRecord.objects.filter(
        session__date=today, status='absent'
    ).values('student').distinct().count()

    # Weekly attendance data (last 7 days)
    weekly_data = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        total = AttendanceRecord.objects.filter(session__date=d).count()
        present = AttendanceRecord.objects.filter(
            session__date=d, status__in=['present', 'late']
        ).count()
        pct = round((present / total * 100), 1) if total > 0 else 0
        weekly_data.append({'day': d.strftime('%a'), 'date': str(d), 'pct': pct})

    # Low attendance students (< 75%)
    low_attendance = []
    for student in Student.objects.filter(is_active=True)[:50]:
        if student.attendance_percentage < 75:
            low_attendance.append(student)
    low_attendance = sorted(low_attendance, key=lambda s: s.attendance_percentage)[:5]

    # Recent records
    recent_records = AttendanceRecord.objects.select_related(
        'student', 'session__course'
    ).order_by('-marked_at')[:10]

    # Dept-wise attendance
    departments = Department.objects.annotate(
        total_s=Count('student', filter=Q(student__is_active=True))
    )

    context = {
        'total_students': total_students,
        'total_courses':  total_courses,
        'present_today':  present_today,
        'absent_today':   absent_today,
        'today_sessions': today_sessions,
        'weekly_data':    json.dumps(weekly_data),
        'low_attendance': low_attendance,
        'recent_records': recent_records,
        'departments':    departments,
        'today':          today,
    }
    return render(request, 'attendance_app/dashboard.html', context)


# ─── STUDENTS ──────────────────────────────────────────────────────────────────

@login_required
def student_list(request):
    q = request.GET.get('q', '')
    dept_id = request.GET.get('dept', '')
    students = Student.objects.select_related('department').filter(is_active=True)
    if q:
        students = students.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) |
            Q(student_id__icontains=q) | Q(email__icontains=q)
        )
    if dept_id:
        students = students.filter(department_id=dept_id)
    departments = Department.objects.all()
    return render(request, 'attendance_app/students.html', {
        'students': students, 'departments': departments,
        'q': q, 'dept_id': dept_id
    })


@login_required
@user_passes_test(is_admin)
def student_add(request):
    form = StudentForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Student added successfully.')
        return redirect('student_list')
    return render(request, 'attendance_app/student_form.html', {'form': form, 'title': 'Add Student'})


@login_required
@user_passes_test(is_admin)
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if form.is_valid():
        form.save()
        messages.success(request, 'Student updated.')
        return redirect('student_list')
    return render(request, 'attendance_app/student_form.html', {'form': form, 'title': 'Edit Student'})


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    records = AttendanceRecord.objects.filter(
        student=student
    ).select_related('session__course').order_by('-session__date')[:30]
    enrollments = Enrollment.objects.filter(student=student, is_active=True).select_related('course')
    return render(request, 'attendance_app/student_detail.html', {
        'student': student, 'records': records, 'enrollments': enrollments
    })


# ─── COURSES ───────────────────────────────────────────────────────────────────

@login_required
def course_list(request):
    courses = Course.objects.filter(is_active=True).select_related('department', 'instructor')
    return render(request, 'attendance_app/courses.html', {'courses': courses})


@login_required
@user_passes_test(is_admin)
def course_add(request):
    form = CourseForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Course created.')
        return redirect('course_list')
    return render(request, 'attendance_app/course_form.html', {'form': form, 'title': 'Add Course'})


# ─── ATTENDANCE ────────────────────────────────────────────────────────────────

@login_required
def attendance_mark(request):
    """Select course & date → mark attendance for all enrolled students."""
    courses = Course.objects.filter(is_active=True)
    selected_course = None
    session = None
    records = []

    if request.method == 'POST' and 'load_session' in request.POST:
        course_id = request.POST.get('course_id')
        session_date = request.POST.get('session_date')
        selected_course = get_object_or_404(Course, pk=course_id)
        session, _ = AttendanceSession.objects.get_or_create(
            course=selected_course,
            date=session_date,
            defaults={
                'start_time': '09:00',
                'end_time': '10:30',
                'created_by': request.user
            }
        )
        enrollments = Enrollment.objects.filter(
            course=selected_course, is_active=True
        ).select_related('student')
        for enr in enrollments:
            rec, _ = AttendanceRecord.objects.get_or_create(
                session=session,
                student=enr.student,
                defaults={'marked_by': request.user}
            )
            records.append(rec)

    elif request.method == 'POST' and 'save_attendance' in request.POST:
        session_id = request.POST.get('session_id')
        session = get_object_or_404(AttendanceSession, pk=session_id)
        for key, value in request.POST.items():
            if key.startswith('status_'):
                record_id = key.split('_')[1]
                try:
                    rec = AttendanceRecord.objects.get(pk=record_id, session=session)
                    rec.status = value
                    rec.marked_by = request.user
                    checkin = request.POST.get(f'checkin_{record_id}', '')
                    if checkin:
                        rec.check_in_time = checkin
                    rec.save()
                except AttendanceRecord.DoesNotExist:
                    pass
        messages.success(request, f'Attendance saved for {session.course.code} on {session.date}.')
        return redirect('dashboard')

    return render(request, 'attendance_app/mark_attendance.html', {
        'courses': courses,
        'selected_course': selected_course,
        'session': session,
        'records': records,
        'today': date.today().isoformat(),
    })


@login_required
def attendance_report(request):
    courses = Course.objects.filter(is_active=True)
    students = Student.objects.filter(is_active=True).select_related('department')

    selected_course_id = request.GET.get('course')
    from_date = request.GET.get('from_date', (date.today() - timedelta(days=30)).isoformat())
    to_date   = request.GET.get('to_date', date.today().isoformat())

    records = AttendanceRecord.objects.select_related(
        'student', 'session__course'
    ).filter(session__date__gte=from_date, session__date__lte=to_date)

    if selected_course_id:
        records = records.filter(session__course_id=selected_course_id)

    # CSV export
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Student ID', 'Name', 'Course', 'Date', 'Status', 'Check-In Time'])
        for r in records:
            writer.writerow([
                r.student.student_id, r.student.full_name,
                r.session.course.code, r.session.date,
                r.get_status_display(), r.check_in_time or '—'
            ])
        return response

    return render(request, 'attendance_app/report.html', {
        'courses': courses,
        'records': records[:200],
        'from_date': from_date,
        'to_date': to_date,
        'selected_course_id': selected_course_id,
    })


# ─── API (JSON) ────────────────────────────────────────────────────────────────

@login_required
def api_dashboard_stats(request):
    today = date.today()
    present = AttendanceRecord.objects.filter(
        session__date=today, status__in=['present', 'late']
    ).values('student').distinct().count()
    absent = AttendanceRecord.objects.filter(
        session__date=today, status='absent'
    ).values('student').distinct().count()
    return JsonResponse({'present': present, 'absent': absent, 'date': str(today)})
