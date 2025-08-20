from django.contrib import admin
from .models import TimetableSlot, ClassSchedule


@admin.register(TimetableSlot)
class TimetableSlotAdmin(admin.ModelAdmin):
    list_display = (
        'slot_name', 'day_of_week', 'start_time', 'end_time',
        'slot_type', 'duration_minutes', 'is_active'
    )
    list_filter = ('day_of_week', 'slot_type', 'is_active')
    search_fields = ('slot_name',)
    ordering = ('day_of_week', 'start_time')


@admin.register(ClassSchedule)
class ClassScheduleAdmin(admin.ModelAdmin):
    list_display = (
        'course_offering', 'section_name', 'course_code', 'timetable_slot',
        'faculty', 'schedule_type', 'room_number', 'building', 'is_active'
    )
    list_filter = ('schedule_type', 'is_active', 'timetable_slot__day_of_week')
    search_fields = (
        'course_offering__course_structure__course__course_code',
        'course_offering__section__name',
        'faculty__name', 'room_number', 'building'
    )
    autocomplete_fields = ('course_offering', 'timetable_slot', 'faculty')


