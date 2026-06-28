from django.contrib import admin
from .models import Department, Student, Course, Enrollment, AttendanceSession, AttendanceRecord


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'created_at']
    search_fields = ['name', 'code']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'full_name', 'department', 'year_of_study', 'is_active']
    list_filter  = ['department', 'year_of_study', 'is_active']
    search_fields = ['student_id', 'first_name', 'last_name', 'email']
    readonly_fields = ['enrolled_at']

    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Name'


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'department', 'instructor', 'semester', 'is_active']
    list_filter  = ['department', 'semester', 'is_active']
    search_fields = ['code', 'name']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrolled_on', 'is_active']
    list_filter  = ['course', 'is_active']
    search_fields = ['student__student_id', 'course__code']


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ['course', 'date', 'start_time', 'present_count', 'absent_count', 'attendance_rate', 'is_locked']
    list_filter  = ['course', 'date', 'is_locked']
    date_hierarchy = 'date'

    def present_count(self, obj): return obj.present_count
    def absent_count(self, obj): return obj.absent_count
    def attendance_rate(self, obj): return f"{obj.attendance_rate}%"


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'session', 'status', 'check_in_time', 'marked_at']
    list_filter  = ['status', 'session__course', 'session__date']
    search_fields = ['student__student_id', 'student__first_name']
    list_editable = ['status']
