from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import date
from scheduling.models import ClassSchedule
from students.models import Student
from faculty.models import Faculty

class AttendanceSession(models.Model):
    """Represents a single class session for attendance tracking"""
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    class_schedule = models.ForeignKey(
        ClassSchedule, 
        on_delete=models.CASCADE, 
        related_name='attendance_sessions'
    )
    session_date = models.DateField(default=date.today)
    conducted_by = models.ForeignKey(
        Faculty, 
        on_delete=models.CASCADE, 
        related_name='conducted_sessions'
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='scheduled')
    
    # Session timing
    actual_start_time = models.TimeField(blank=True, null=True)
    actual_end_time = models.TimeField(blank=True, null=True)
    
    # Session details
    topic_covered = models.CharField(max_length=200, blank=True, null=True)
    session_notes = models.TextField(blank=True, null=True)
    
    # Attendance statistics
    total_students = models.PositiveIntegerField(default=0)
    present_count = models.PositiveIntegerField(default=0)
    absent_count = models.PositiveIntegerField(default=0)
    late_count = models.PositiveIntegerField(default=0)
    
    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.class_schedule.course_code} - {self.class_schedule.section_name} - {self.session_date}"
    
    @property
    def attendance_percentage(self):
        """Calculate attendance percentage for this session"""
        if self.total_students == 0:
            return 0
        return round((self.present_count / self.total_students) * 100, 2)
    
    @property
    def course_code(self):
        """Get course code from class schedule"""
        return self.class_schedule.course_code
    
    @property
    def section_name(self):
        """Get section name from class schedule"""
        return self.class_schedule.section_name
    
    @property
    def duration_minutes(self):
        """Calculate actual session duration"""
        if self.actual_start_time and self.actual_end_time:
            start_minutes = self.actual_start_time.hour * 60 + self.actual_start_time.minute
            end_minutes = self.actual_end_time.hour * 60 + self.actual_end_time.minute
            return end_minutes - start_minutes
        return None
    
    def update_attendance_counts(self):
        """Update attendance counts based on attendance records"""
        records = self.attendance_records.all()
        self.total_students = records.count()
        self.present_count = records.filter(status='present').count()
        self.absent_count = records.filter(status='absent').count()
        self.late_count = records.filter(status='late').count()
        self.save()
    
    def complete_session(self):
        """Mark session as completed"""
        if self.status in ['scheduled', 'ongoing']:
            self.status = 'completed'
            self.completed_at = timezone.now()
            self.update_attendance_counts()
            self.save()
    
    def clean(self):
        if self.actual_start_time and self.actual_end_time:
            if self.actual_start_time >= self.actual_end_time:
                raise ValidationError("Start time must be before end time")
    
    class Meta:
        db_table = 'attendance_session'
        unique_together = ['class_schedule', 'session_date']
        ordering = ['-session_date', 'class_schedule__timetable_slot__start_time']
        verbose_name = 'Attendance Session'
        verbose_name_plural = 'Attendance Sessions'


class AttendanceRecord(models.Model):
    """Individual student attendance record for a session"""
    ATTENDANCE_STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused Absence'),
        ('medical', 'Medical Leave'),
    ]
    
    attendance_session = models.ForeignKey(
        AttendanceSession, 
        on_delete=models.CASCADE, 
        related_name='attendance_records'
    )
    student = models.ForeignKey(
        Student, 
        on_delete=models.CASCADE, 
        related_name='attendance_records'
    )
    status = models.CharField(max_length=10, choices=ATTENDANCE_STATUS_CHOICES, default='absent')
    
    # Timing details for present/late students
    marked_at = models.DateTimeField(auto_now_add=True)
    arrival_time = models.TimeField(blank=True, null=True)
    
    # Additional details
    remarks = models.CharField(max_length=200, blank=True, null=True)
    marked_by = models.ForeignKey(
        Faculty, 
        on_delete=models.CASCADE, 
        related_name='marked_attendance',
        blank=True, 
        null=True
    )
    
    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.student.usn} - {self.attendance_session} - {self.get_status_display()}"
    
    @property
    def student_name(self):
        """Get student name"""
        return self.student.name
    
    @property
    def student_usn(self):
        """Get student USN"""
        return self.student.usn
    
    @property
    def is_present(self):
        """Check if student is present (present or late)"""
        return self.status in ['present', 'late']
    
    @property
    def session_info(self):
        """Get session information string"""
        return f"{self.attendance_session.course_code} - {self.attendance_session.session_date}"
    
    def clean(self):
        # Validate that student is enrolled in the course
        course_offering = self.attendance_session.class_schedule.course_offering
        if not course_offering.student_mappings.filter(student=self.student, is_active=True).exists():
            raise ValidationError(
                f"Student {self.student.usn} is not enrolled in {course_offering}"
            )
    
    class Meta:
        db_table = 'attendance_record'
        unique_together = ['attendance_session', 'student']
        ordering = ['student__usn']
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'

class StudentAttendanceSummary(models.Model):
    """Aggregated attendance summary per student per course"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_summaries')
    class_schedule = models.ForeignKey(ClassSchedule, on_delete=models.CASCADE, related_name='attendance_summaries')
    
    # Attendance counts
    total_classes = models.PositiveIntegerField(default=0)
    present_classes = models.PositiveIntegerField(default=0)
    absent_classes = models.PositiveIntegerField(default=0)
    late_classes = models.PositiveIntegerField(default=0)
    excused_classes = models.PositiveIntegerField(default=0)
    
    # Calculated percentage
    attendance_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    
    # Tracking
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.student.usn} - {self.class_schedule.course_code} - {self.attendance_percentage}%"
    
    @property
    def is_shortage(self):
        """Check if attendance is below 75%"""
        return self.attendance_percentage < 75
    
    def update_summary(self):
        """Update attendance summary from attendance records"""
        records = AttendanceRecord.objects.filter(
            student=self.student,
            attendance_session__class_schedule=self.class_schedule
        )
        
        self.total_classes = records.count()
        self.present_classes = records.filter(status='present').count()
        self.absent_classes = records.filter(status='absent').count()
        self.late_classes = records.filter(status='late').count()
        self.excused_classes = records.filter(status__in=['excused', 'medical']).count()
        
        if self.total_classes > 0:
            # Count present and late as attended
            attended_classes = self.present_classes + self.late_classes
            self.attendance_percentage = round((attended_classes / self.total_classes) * 100, 2)
        else:
            self.attendance_percentage = 0
        
        self.save()
    
    class Meta:
        db_table = 'student_attendance_summary'
        unique_together = ['student', 'class_schedule']
        ordering = ['student__usn', 'class_schedule__course_offering__course_structure__course__course_code']
        verbose_name = 'Student Attendance Summary'
        verbose_name_plural = 'Student Attendance Summaries'
