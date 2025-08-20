from django.urls import path
from . import views

urlpatterns = [
    # Attendance sessions
    path('sessions/', views.AttendanceSessionListCreateView.as_view(), name='attendance-session-list-create'),
    path('sessions/<int:pk>/', views.AttendanceSessionDetailView.as_view(), name='attendance-session-detail'),
    path('sessions/<int:session_id>/start/', views.start_session, name='attendance-session-start'),
    path('sessions/<int:session_id>/complete/', views.complete_session, name='attendance-session-complete'),
    path('sessions/by-schedule/<int:schedule_id>/', views.sessions_for_schedule, name='attendance-sessions-for-schedule'),
    path('sessions/create-today/<int:schedule_id>/', views.create_today_session_for_schedule, name='attendance-session-create-today'),

    # Attendance records
    path('records/', views.AttendanceRecordListCreateView.as_view(), name='attendance-record-list-create'),
    path('records/<int:pk>/', views.AttendanceRecordDetailView.as_view(), name='attendance-record-detail'),
    path('records/bulk/', views.bulk_mark_attendance, name='attendance-record-bulk'),

    # Statistics and summaries
    path('stats/', views.attendance_stats, name='attendance-stats'),
    path('summary/student/<str:student_usn>/', views.student_attendance_summary, name='attendance-student-summary'),
]



