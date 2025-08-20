from django.contrib import admin
from .models import AttendanceSession, AttendanceRecord, StudentAttendanceSummary


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = (
        'class_schedule', 'session_date', 'conducted_by', 'status',
        'total_students', 'present_count', 'absent_count', 'late_count'
    )
    list_filter = ('status', 'session_date')
    search_fields = (
        'class_schedule__course_offering__course_structure__course__course_code',
        'conducted_by__name',
    )
    autocomplete_fields = ('class_schedule', 'conducted_by')


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = (
        'attendance_session', 'student', 'status', 'arrival_time', 'marked_by', 'marked_at'
    )
    list_filter = ('status',)
    search_fields = ('student__usn', 'student__name')
    autocomplete_fields = ('attendance_session', 'student', 'marked_by')


@admin.register(StudentAttendanceSummary)
class StudentAttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = (
        'student', 'class_schedule', 'attendance_percentage', 'total_classes',
        'present_classes', 'absent_classes', 'late_classes', 'excused_classes',
        'last_updated'
    )
    list_filter = ()
    search_fields = ('student__usn', 'student__name')
    autocomplete_fields = ('student', 'class_schedule')

