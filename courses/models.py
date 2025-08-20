from django.db import models
from academic.models import SPBGroupSemester
from students.models import Section
from faculty.models import Faculty

class Course(models.Model):
    """Master course catalog"""
    course_code = models.CharField(max_length=20, unique=True)
    course_name = models.CharField(max_length=255)
    credit = models.IntegerField(default=3, help_text="Total credits for the course")
    L = models.IntegerField(default=3, help_text="Lecture hours per week")
    T = models.IntegerField(default=1, help_text="Tutorial hours per week")
    P = models.IntegerField(default=0, help_text="Practical hours per week")
    CIE = models.IntegerField(default=50, help_text="Continuous Internal Evaluation marks")
    SEE = models.IntegerField(default=50, help_text="Semester End Examination marks")
    
    # Additional fields
    description = models.TextField(blank=True, null=True)
    prerequisites = models.TextField(blank=True, null=True, help_text="Prerequisites for this course")
    learning_outcomes = models.TextField(blank=True, null=True)
    syllabus = models.TextField(blank=True, null=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.course_code} - {self.course_name}"
    
    @property
    def total_hours(self):
        """Calculate total contact hours per week"""
        return self.L + self.T + self.P
    
    @property
    def total_marks(self):
        """Calculate total marks for the course"""
        return self.CIE + self.SEE
    
    class Meta:
        db_table = 'course'
        ordering = ['course_code']

class SEEMode(models.Model):
    """SEE (Semester End Exam) modes like Practical, Theory, Jury, etc."""
    mode = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.mode
    
    class Meta:
        db_table = 'see_modes'
        ordering = ['mode']
        verbose_name = 'SEE Mode'
        verbose_name_plural = 'SEE Modes'

class CourseCategory(models.Model):
    """Course categories like Major, Minor, VAC, AEC based on UGC norms"""
    category = models.CharField(max_length=50, unique=True)
    desc = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.category
    
    class Meta:
        db_table = 'course_category'
        ordering = ['category']
        verbose_name = 'Course Category'
        verbose_name_plural = 'Course Categories'

class CourseStructure(models.Model):
    """Course structure mapping courses to specific SPB group semesters"""
    spb_group_semester = models.ForeignKey(
        SPBGroupSemester, 
        on_delete=models.CASCADE, 
        related_name='course_structures'
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='structures')
    course_category = models.ForeignKey(
        CourseCategory, 
        on_delete=models.CASCADE, 
        related_name='course_structures'
    )
    see_mode = models.ForeignKey(
        SEEMode, 
        on_delete=models.CASCADE, 
        related_name='course_structures'
    )
    
    is_elective = models.BooleanField(
        default=False, 
        help_text="Whether this course is elective or core"
    )
    is_active = models.BooleanField(
        default=True, 
        help_text="Whether this course is available in current curriculum"
    )
    
    # Additional fields
    min_students = models.IntegerField(
        default=5, 
        help_text="Minimum students required to run this course"
    )
    max_students = models.IntegerField(
        default=60, 
        help_text="Maximum students allowed in this course"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.course.course_code} - {self.spb_group_semester}"
    
    class Meta:
        db_table = 'course_structure'
        unique_together = ['spb_group_semester', 'course']
        ordering = ['spb_group_semester', 'course__course_code']
        verbose_name = 'Course Structure'
        verbose_name_plural = 'Course Structures'

class CourseOffering(models.Model):
    """Course offerings for specific sections"""
    course_structure = models.ForeignKey(
        CourseStructure, 
        on_delete=models.CASCADE, 
        related_name='offerings'
    )
    section = models.ForeignKey(
        Section, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='course_offerings',
        help_text="Optional - if course is section-specific"
    )
    
    # Offering details
    max_capacity = models.IntegerField(
        default=60, 
        help_text="Maximum students for this offering"
    )
    current_enrollment = models.IntegerField(
        default=0, 
        help_text="Current number of enrolled students"
    )
    
    # Status
    STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('open', 'Open for Registration'),
        ('running', 'Currently Running'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planning')
    
    # Dates
    registration_start = models.DateTimeField(blank=True, null=True)
    registration_end = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        section_info = f" - {self.section.name}" if self.section else ""
        return f"{self.course_structure.course.course_code}{section_info}"
    
    @property
    def is_full(self):
        """Check if the offering is at full capacity"""
        return self.current_enrollment >= self.max_capacity
    
    @property
    def available_seats(self):
        """Get number of available seats"""
        return max(0, self.max_capacity - self.current_enrollment)
    
    class Meta:
        db_table = 'course_offering'
        ordering = ['course_structure', 'section']
        verbose_name = 'Course Offering'
        verbose_name_plural = 'Course Offerings'

class FacultyAllocation(models.Model):
    """Faculty allocation to course offerings"""
    course_offering = models.ForeignKey(
        CourseOffering, 
        on_delete=models.CASCADE, 
        related_name='faculty_allocations'
    )
    faculty = models.ForeignKey(
        Faculty, 
        on_delete=models.CASCADE, 
        related_name='course_allocations'
    )
    
    # Role in the course
    ROLE_CHOICES = [
        ('instructor', 'Primary Instructor'),
        ('co_instructor', 'Co-Instructor'),
        ('lab_instructor', 'Lab Instructor'),
        ('tutor', 'Tutor'),
        ('guest', 'Guest Lecturer'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='instructor')
    
    # Workload distribution
    lecture_hours = models.FloatField(default=0, help_text="Lecture hours per week")
    tutorial_hours = models.FloatField(default=0, help_text="Tutorial hours per week")
    practical_hours = models.FloatField(default=0, help_text="Practical hours per week")
    
    # Status
    is_active = models.BooleanField(default=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.faculty.name} - {self.course_offering} ({self.role})"
    
    @property
    def total_hours(self):
        """Calculate total teaching hours per week"""
        return self.lecture_hours + self.tutorial_hours + self.practical_hours
    
    class Meta:
        db_table = 'faculty_allocation'
        unique_together = ['course_offering', 'faculty', 'role']
        ordering = ['course_offering', 'role', 'faculty__name']
        verbose_name = 'Faculty Allocation'
        verbose_name_plural = 'Faculty Allocations'
