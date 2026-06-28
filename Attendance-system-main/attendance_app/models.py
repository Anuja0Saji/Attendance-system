from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} — {self.name}"

    class Meta:
        ordering = ['name']


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    student_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    year_of_study = models.PositiveSmallIntegerField(default=1)
    phone = models.CharField(max_length=15, blank=True)
    profile_photo = models.ImageField(upload_to='student_photos/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    enrolled_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_id} — {self.full_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def attendance_percentage(self):
        total = AttendanceRecord.objects.filter(student=self).count()
        if total == 0:
            return 0
        present = AttendanceRecord.objects.filter(
            student=self, status__in=['present', 'late']
        ).count()
        return round((present / total) * 100, 1)

    class Meta:
        ordering = ['student_id']


class Course(models.Model):
    code = models.CharField(max_length=15, unique=True)
    name = models.CharField(max_length=150)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    instructor = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='courses_taught'
    )
    credits = models.PositiveSmallIntegerField(default=3)
    schedule_days = models.CharField(max_length=50, blank=True, help_text="e.g. Mon,Wed,Fri")
    schedule_time = models.CharField(max_length=30, blank=True, help_text="e.g. 09:00-10:30")
    room = models.CharField(max_length=30, blank=True)
    semester = models.CharField(max_length=20, default='Fall 2025')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} — {self.name}"

    class Meta:
        ordering = ['code']


class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_on = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('student', 'course')
        ordering = ['-enrolled_on']

    def __str__(self):
        return f"{self.student.student_id} → {self.course.code}"


class AttendanceSession(models.Model):
    """A single class session for which attendance is recorded."""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sessions')
    date = models.DateField(default=timezone.now)
    start_time = models.TimeField()
    end_time = models.TimeField()
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)
    is_locked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('course', 'date', 'start_time')
        ordering = ['-date', '-start_time']

    def __str__(self):
        return f"{self.course.code} | {self.date} {self.start_time}"

    @property
    def present_count(self):
        return self.records.filter(status__in=['present', 'late']).count()

    @property
    def absent_count(self):
        return self.records.filter(status='absent').count()

    @property
    def total_count(self):
        return self.records.count()

    @property
    def attendance_rate(self):
        if self.total_count == 0:
            return 0
        return round((self.present_count / self.total_count) * 100, 1)


class AttendanceRecord(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent',  'Absent'),
        ('late',    'Late'),
        ('excused', 'Excused'),
    ]

    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name='records')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='absent')
    check_in_time = models.TimeField(null=True, blank=True)
    remarks = models.CharField(max_length=200, blank=True)
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    marked_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('session', 'student')
        ordering = ['student__student_id']

    def __str__(self):
        return f"{self.student.student_id} | {self.session} | {self.get_status_display()}"

    @property
    def is_present(self):
        return self.status in ('present', 'late')
