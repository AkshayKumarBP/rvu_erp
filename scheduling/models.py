from django.db import models
from django.core.exceptions import ValidationError
from courses.models import CourseOffering
from students.models import Section
from faculty.models import Faculty

class TimetableSlot(models.Model):
    """Represents a time slot in the weekly timetable"""
    DAY_CHOICES = [
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    ]
    
    SLOT_TYPE_CHOICES = [
        ('lecture', 'Lecture'),
        ('tutorial', 'Tutorial'),
        ('practical', 'Practical/Lab'),
        ('break', 'Break'),
        ('lunch', 'Lunch Break'),
    ]
    
    slot_name = models.CharField(max_length=20, unique=True)  # e.g., "1", "2", "3", "L1", "B1"
    day_of_week = models.CharField(max_length=10, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_type = models.CharField(max_length=10, choices=SLOT_TYPE_CHOICES, default='lecture')
    duration_minutes = models.PositiveIntegerField()  # Duration in minutes
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.slot_name} - {self.get_day_of_week_display()} ({self.start_time}-{self.end_time})"
    
    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError("Start time must be before end time")
        
        # Calculate duration based on time difference
        start_minutes = self.start_time.hour * 60 + self.start_time.minute
        end_minutes = self.end_time.hour * 60 + self.end_time.minute
        calculated_duration = end_minutes - start_minutes
        
        if self.duration_minutes != calculated_duration:
            self.duration_minutes = calculated_duration
    
    class Meta:
        db_table = 'timetable_slot'
        unique_together = ['day_of_week', 'start_time', 'end_time']
        ordering = ['day_of_week', 'start_time']
        verbose_name = 'Timetable Slot'
        verbose_name_plural = 'Timetable Slots'


class ClassSchedule(models.Model):
    """Represents scheduled classes for course offerings"""
    SCHEDULE_TYPE_CHOICES = [
        ('regular', 'Regular Class'),
        ('makeup', 'Makeup Class'),
        ('extra', 'Extra Class'),
        ('exam', 'Examination'),
        ('cancelled', 'Cancelled'),
    ]
    
    course_offering = models.ForeignKey(
        CourseOffering, 
        on_delete=models.CASCADE, 
        related_name='class_schedules'
    )
    timetable_slot = models.ForeignKey(
        TimetableSlot, 
        on_delete=models.CASCADE, 
        related_name='scheduled_classes'
    )
    faculty = models.ForeignKey(
        Faculty, 
        on_delete=models.CASCADE, 
        related_name='scheduled_classes'
    )
    room_number = models.CharField(max_length=20, blank=True, null=True)
    building = models.CharField(max_length=50, blank=True, null=True)
    schedule_type = models.CharField(max_length=10, choices=SCHEDULE_TYPE_CHOICES, default='regular')
    topic = models.CharField(max_length=200, blank=True, null=True)  # Class topic/subject
    is_active = models.BooleanField(default=True)
    
    # Override specific date if it's not a regular weekly schedule
    specific_date = models.DateField(blank=True, null=True)
    
    # Additional notes
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.course_offering} - {self.timetable_slot} ({self.faculty.name})"
    
    @property
    def full_location(self):
        """Return full location string"""
        if self.room_number and self.building:
            return f"Room {self.room_number}, {self.building}"
        elif self.room_number:
            return f"Room {self.room_number}"
        elif self.building:
            return self.building
        return "TBA"
    
    @property 
    def section_name(self):
        """Get section name from course offering"""
        return self.course_offering.section.name
    
    @property
    def course_code(self):
        """Get course code from course offering"""
        return self.course_offering.course_structure.course.course_code
    
    def clean(self):
        # Ensure no conflicting schedules for the same slot and section
        if self.pk:  # If updating existing record
            conflicting = ClassSchedule.objects.filter(
                timetable_slot=self.timetable_slot,
                course_offering__section=self.course_offering.section,
                is_active=True
            ).exclude(pk=self.pk)
        else:  # If creating new record
            conflicting = ClassSchedule.objects.filter(
                timetable_slot=self.timetable_slot,
                course_offering__section=self.course_offering.section,
                is_active=True
            )
        
        if conflicting.exists():
            raise ValidationError(
                f"Time slot {self.timetable_slot} is already occupied for section {self.course_offering.section.name}"
            )
        
        # Ensure faculty is not double-booked
        if self.pk:
            faculty_conflicting = ClassSchedule.objects.filter(
                timetable_slot=self.timetable_slot,
                faculty=self.faculty,
                is_active=True
            ).exclude(pk=self.pk)
        else:
            faculty_conflicting = ClassSchedule.objects.filter(
                timetable_slot=self.timetable_slot,
                faculty=self.faculty,
                is_active=True
            )
        
        if faculty_conflicting.exists():
            raise ValidationError(
                f"Faculty {self.faculty.name} is already scheduled for time slot {self.timetable_slot}"
            )
    
    class Meta:
        db_table = 'class_schedule'
        unique_together = [
            ['timetable_slot', 'course_offering'],  # One course per slot per section
            ['timetable_slot', 'faculty'],  # One faculty per slot
        ]
        ordering = ['timetable_slot__day_of_week', 'timetable_slot__start_time', 'course_offering__section']
        verbose_name = 'Class Schedule'
        verbose_name_plural = 'Class Schedules'
