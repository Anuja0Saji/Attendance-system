from django import forms
from .models import Student, Course, AttendanceSession, AttendanceRecord, Department


class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Username', 'autofocus': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password'})
    )


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'student_id', 'first_name', 'last_name', 'email',
            'department', 'year_of_study', 'phone', 'is_active'
        ]
        widgets = {
            'student_id':    forms.TextInput(attrs={'placeholder': 'e.g. STU-2024-0001'}),
            'first_name':    forms.TextInput(attrs={'placeholder': 'First name'}),
            'last_name':     forms.TextInput(attrs={'placeholder': 'Last name'}),
            'email':         forms.EmailInput(attrs={'placeholder': 'student@university.edu'}),
            'phone':         forms.TextInput(attrs={'placeholder': '+91 XXXXX XXXXX'}),
            'year_of_study': forms.NumberInput(attrs={'min': 1, 'max': 6}),
        }


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            'code', 'name', 'department', 'instructor',
            'credits', 'schedule_days', 'schedule_time', 'room', 'semester'
        ]
        widgets = {
            'code':           forms.TextInput(attrs={'placeholder': 'e.g. CS301'}),
            'name':           forms.TextInput(attrs={'placeholder': 'Course name'}),
            'schedule_days':  forms.TextInput(attrs={'placeholder': 'Mon,Wed,Fri'}),
            'schedule_time':  forms.TextInput(attrs={'placeholder': '09:00-10:30'}),
            'room':           forms.TextInput(attrs={'placeholder': 'Hall A-12'}),
        }


class AttendanceSessionForm(forms.ModelForm):
    class Meta:
        model = AttendanceSession
        fields = ['course', 'date', 'start_time', 'end_time', 'notes']
        widgets = {
            'date':       forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time':   forms.TimeInput(attrs={'type': 'time'}),
        }


class BulkAttendanceForm(forms.Form):
    course = forms.ModelChoiceField(queryset=Course.objects.filter(is_active=True))
    date   = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
