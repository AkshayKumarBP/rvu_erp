from django.db import models
from institution.models import SPBGroup
from academic.models import SPBGroupSemester

class StdProfileGroup(models.Model):
    """Student profile group for additional student information"""
    phone = models.CharField(max_length=15, blank=True, null=True)
    dob = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=10, choices=[
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ])
    join_year = models.IntegerField()
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Profile Group - {self.gender} - {self.join_year}"
    
    class Meta:
        db_table = 'std_profile_group'
        ordering = ['-join_year', 'gender']
        verbose_name = 'Student Profile Group'
        verbose_name_plural = 'Student Profile Groups'

class Section(models.Model):
    """Section per cohort (A, B, C, etc.)"""
    name = models.CharField(max_length=10, unique=True)  # A, B, C...
    description = models.TextField(blank=True, null=True)
    capacity = models.IntegerField(default=60, help_text="Maximum students per section")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Section {self.name}"
    
    @property
    def current_strength(self):
        """Get current number of students in this section"""
        return self.students.filter(is_active=True).count()
    
    class Meta:
        db_table = 'section'
        ordering = ['name']

class Student(models.Model):
    """Student model with USN as primary key"""
    usn = models.CharField(max_length=20, primary_key=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    spb_group = models.ForeignKey(SPBGroup, on_delete=models.CASCADE, related_name='students')
    current_spb_group_semester = models.ForeignKey(
        SPBGroupSemester, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='current_students',
        help_text="Current semester the student is enrolled in"
    )
    current_section = models.ForeignKey(
        Section, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='students'
    )
    std_profile_group = models.ForeignKey(
        StdProfileGroup, 
        on_delete=models.CASCADE, 
        related_name='students'
    )
    
    # Additional fields
    is_active = models.BooleanField(default=True)
    admission_date = models.DateField()
    graduation_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.usn} - {self.name}"
    
    @property
    def current_semester_number(self):
        """Get current semester number"""
        return self.current_spb_group_semester.semester_number if self.current_spb_group_semester else None
    
    @property
    def academic_year(self):
        """Get current academic year"""
        return self.current_spb_group_semester.academic_year if self.current_spb_group_semester else None
    
    class Meta:
        db_table = 'student'
        ordering = ['usn']

class SectionHistory(models.Model):
    """Track student section changes over time"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='section_history')
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='section_history')
    spb_group_semester = models.ForeignKey(
        SPBGroupSemester, 
        on_delete=models.CASCADE, 
        related_name='section_histories'
    )
    updated_on = models.DateField()
    reason = models.TextField(blank=True, null=True, help_text="Reason for section change")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.student.usn} - {self.section.name} - {self.spb_group_semester}"
    
    class Meta:
        db_table = 'section_history'
        ordering = ['-updated_on', 'student__usn']
        verbose_name = 'Section History'
        verbose_name_plural = 'Section Histories'
        unique_together = ['student', 'spb_group_semester']  # One record per student per semester

class StudentSemesterMap(models.Model):
    """Track student progression through semesters"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='semester_maps')
    spb_group_semester = models.ForeignKey(
        SPBGroupSemester, 
        on_delete=models.CASCADE, 
        related_name='student_maps'
    )
    is_promoted = models.BooleanField(default=True, help_text="Whether student was promoted to this semester")
    remarks = models.TextField(blank=True, null=True)
    cgpa = models.FloatField(blank=True, null=True, help_text="CGPA at end of this semester")
    sgpa = models.FloatField(blank=True, null=True, help_text="SGPA for this semester")
    
    # Status choices
    STATUS_CHOICES = [
        ('enrolled', 'Enrolled'),
        ('promoted', 'Promoted'),
        ('detained', 'Detained'),
        ('dropped', 'Dropped'),
        ('completed', 'Completed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='enrolled')
    
    enrollment_date = models.DateField()
    completion_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.student.usn} - {self.spb_group_semester} - {self.status}"
    
    class Meta:
        db_table = 'student_semester_map'
        ordering = ['-spb_group_semester__semester__academic_year__year_label', 
                   'spb_group_semester__semester__number', 'student__usn']
        unique_together = ['student', 'spb_group_semester']
        verbose_name = 'Student Semester Map'
        verbose_name_plural = 'Student Semester Maps'

# Import here to avoid circular imports
from courses.models import CourseOffering

class StudentMapping(models.Model):
    """Student mapping to course offerings (from student_mapping table)"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='course_mappings')
    course_offering = models.ForeignKey(
        CourseOffering, 
        on_delete=models.CASCADE, 
        related_name='student_mappings'
    )
    
    # Enrollment details
    enrollment_date = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    # Performance tracking
    attendance_percentage = models.FloatField(
        default=0.0, 
        help_text="Attendance percentage for this course"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.student.usn} - {self.course_offering}"
    
    class Meta:
        db_table = 'student_mapping'
        unique_together = ['student', 'course_offering']
        ordering = ['student__usn', 'course_offering']
        verbose_name = 'Student Course Mapping'
        verbose_name_plural = 'Student Course Mappings'

class CourseRegistration(models.Model):
    """Dynamic course registration for electives and additional courses"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='registrations')
    course_offering = models.ForeignKey(
        CourseOffering, 
        on_delete=models.CASCADE, 
        related_name='registrations'
    )
    
    registration_date = models.DateField()
    
    # Registration status
    STATUS_CHOICES = [
        ('registered', 'Registered'),
        ('waitlisted', 'Waitlisted'),
        ('approved', 'Approved'),
        ('dropped', 'Dropped'),
        ('completed', 'Completed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='registered')
    
    # Course type for the student
    COURSE_TYPE_CHOICES = [
        ('core', 'Core'),
        ('elective', 'Elective'),
        ('minor', 'Minor'),
        ('audit', 'Audit'),
        ('remedial', 'Remedial'),
    ]
    course_type = models.CharField(max_length=20, choices=COURSE_TYPE_CHOICES, default='core')
    
    # Additional information
    priority = models.IntegerField(
        default=1, 
        help_text="Priority for elective course (1 = highest)"
    )
    remarks = models.TextField(blank=True, null=True)
    
    # Approval workflow
    approved_by = models.ForeignKey(
        'faculty.Faculty', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='approved_registrations'
    )
    approved_date = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.student.usn} - {self.course_offering} ({self.status})"
    
    @property
    def is_approved(self):
        return self.status == 'approved'
    
    @property
    def is_active(self):
        return self.status in ['registered', 'approved']
    
    class Meta:
        db_table = 'course_registration'
        unique_together = ['student', 'course_offering']
        ordering = ['-registration_date', 'student__usn']
        verbose_name = 'Course Registration'
        verbose_name_plural = 'Course Registrations'
