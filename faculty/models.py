from django.db import models
from institution.models import School

class FacProfileGroup(models.Model):
    """Faculty profile group for additional faculty information"""
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ]
    
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Faculty Profile Group - {self.gender}"
    
    class Meta:
        db_table = 'fac_profile_group'
        ordering = ['gender']
        verbose_name = 'Faculty Profile Group'
        verbose_name_plural = 'Faculty Profile Groups'

class Faculty(models.Model):
    """Faculty model with extended information"""
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='faculty_members')
    fac_profile_group = models.ForeignKey(
        FacProfileGroup, 
        on_delete=models.CASCADE, 
        related_name='faculty_members'
    )
    
    # Additional fields
    employee_id = models.CharField(max_length=20, unique=True, blank=True, null=True)
    designation = models.CharField(max_length=100, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    date_of_joining = models.DateField(blank=True, null=True)
    qualification = models.TextField(blank=True, null=True)
    specialization = models.TextField(blank=True, null=True)
    experience_years = models.IntegerField(default=0, help_text="Years of teaching experience")
    
    # Employment status
    EMPLOYMENT_STATUS_CHOICES = [
        ('permanent', 'Permanent'),
        ('contract', 'Contract'),
        ('visiting', 'Visiting'),
        ('guest', 'Guest'),
        ('retired', 'Retired'),
    ]
    employment_status = models.CharField(
        max_length=20, 
        choices=EMPLOYMENT_STATUS_CHOICES, 
        default='permanent'
    )
    
    is_active = models.BooleanField(default=True)
    is_hod = models.BooleanField(default=False, help_text="Is Head of Department")
    office_room = models.CharField(max_length=50, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.employee_id})"
    
    @property
    def gender(self):
        return self.fac_profile_group.gender if self.fac_profile_group else None
    
    @property
    def full_designation(self):
        """Get full designation including HOD status"""
        designation = self.designation or 'Faculty'
        if self.is_hod:
            designation += ' (HOD)'
        return designation
    
    class Meta:
        db_table = 'faculty'
        ordering = ['name']
        verbose_name = 'Faculty'
        verbose_name_plural = 'Faculty'
