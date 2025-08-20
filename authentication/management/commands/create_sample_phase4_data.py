from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import time, date

from scheduling.models import TimetableSlot, ClassSchedule
from courses.models import CourseOffering, FacultyAllocation
from faculty.models import Faculty
from attendance.models import AttendanceSession


class Command(BaseCommand):
    help = 'Create sample timetable slots, class schedules, and attendance sessions for Phase 4'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating Phase 4 sample data...'))

        # Create basic weekday slots (Mon-Fri, 09:00-16:00, 1-hour blocks)
        self.create_basic_slots()

        # Create schedules for a few offerings, honoring faculty allocations
        self.create_sample_schedules()

        # Create a session for today for first few schedules
        self.create_today_sessions()

        self.stdout.write(self.style.SUCCESS('Phase 4 sample data created successfully!'))

    def create_basic_slots(self):
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']
        start_hours = [9, 10, 11, 12, 14, 15]  # 1h sessions, lunch gap at 13
        for day in days:
            for idx, hour in enumerate(start_hours, start=1):
                # Ensure global uniqueness of slot_name across all days
                day_prefix = day[:3].title()  # Mon, Tue, ...
                slot_name = f"{day_prefix}-{idx}"
                start_t = time(hour, 0)
                end_t = time(hour + 1, 0)
                TimetableSlot.objects.get_or_create(
                    day_of_week=day,
                    start_time=start_t,
                    end_time=end_t,
                    defaults={
                        'slot_name': slot_name,
                        'slot_type': 'lecture',
                        'duration_minutes': 60,
                        'is_active': True,
                    }
                )

    def create_sample_schedules(self):
        # Pick first few running offerings and their primary instructor allocations
        offerings = CourseOffering.objects.filter(status__in=['planning', 'running']).select_related(
            'course_structure__course', 'section'
        )[:6]
        slots = list(TimetableSlot.objects.filter(day_of_week='monday').order_by('start_time')[:len(offerings)])

        for i, offering in enumerate(offerings):
            # Choose a faculty allocated to this offering
            allocation = FacultyAllocation.objects.filter(course_offering=offering, is_active=True).select_related('faculty').first()
            if not allocation:
                continue
            faculty: Faculty = allocation.faculty

            # Assign a timetable slot (round-robin across week if needed)
            day = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'][i % 5]
            # Use the ith slot for that day
            day_slots = list(TimetableSlot.objects.filter(day_of_week=day).order_by('start_time'))
            if not day_slots:
                continue
            slot = day_slots[i % len(day_slots)]

            ClassSchedule.objects.get_or_create(
                course_offering=offering,
                timetable_slot=slot,
                faculty=faculty,
                defaults={
                    'schedule_type': 'regular',
                    'room_number': f"R-{100 + i}",
                    'building': 'Main Block',
                    'topic': 'Introductory session',
                    'is_active': True,
                }
            )

    def create_today_sessions(self):
        # Create an attendance session for today for the first few schedules
        schedules = ClassSchedule.objects.select_related('faculty').all()[:3]
        for sched in schedules:
            AttendanceSession.objects.get_or_create(
                class_schedule=sched,
                session_date=date.today(),
                defaults={'conducted_by': sched.faculty, 'status': 'scheduled'}
            )


