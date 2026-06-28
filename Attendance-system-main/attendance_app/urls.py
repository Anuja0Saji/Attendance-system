from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('',        views.login_view,  name='login'),
    path('login/',  views.login_view,  name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Students
    path('students/',            views.student_list,   name='student_list'),
    path('students/add/',        views.student_add,    name='student_add'),
    path('students/<int:pk>/',   views.student_detail, name='student_detail'),
    path('students/<int:pk>/edit/', views.student_edit, name='student_edit'),

    # Courses
    path('courses/',      views.course_list, name='course_list'),
    path('courses/add/',  views.course_add,  name='course_add'),

    # Attendance
    path('attendance/mark/',   views.attendance_mark,   name='attendance_mark'),
    path('attendance/report/', views.attendance_report, name='attendance_report'),

    # API
    path('api/stats/', views.api_dashboard_stats, name='api_stats'),
]
