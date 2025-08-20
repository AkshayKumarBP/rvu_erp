from django.urls import path
from . import views

urlpatterns = [
    # Timetable slots
    path('slots/', views.TimetableSlotListCreateView.as_view(), name='timetable-slot-list-create'),
    path('slots/<int:pk>/', views.TimetableSlotDetailView.as_view(), name='timetable-slot-detail'),
    
    # Class schedules
    path('schedules/', views.ClassScheduleListCreateView.as_view(), name='class-schedule-list-create'),
    path('schedules/<int:pk>/', views.ClassScheduleDetailView.as_view(), name='class-schedule-detail'),
    
    # Timetable views
    path('timetable/section/<int:section_id>/', views.section_timetable, name='section-timetable'),
    path('timetable/faculty/<int:faculty_id>/', views.faculty_timetable, name='faculty-timetable'),
    
    # Utilities
    path('slots/availability/', views.slot_availability, name='slot-availability'),
    path('schedules/bulk-create/', views.bulk_schedule_create, name='bulk-schedule-create'),
    path('stats/', views.schedule_stats, name='schedule-stats'),
]
