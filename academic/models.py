from django.db import models
from institution.models import SPBGroup

class AcademicYear(models.Model):
    """Represents an academic year"""
    year_label = models.CharField(max_length=20, unique=True)  # e.g. 2024-25
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.year_label
    
    class Meta:
        db_table = 'academic_year'
        ordering = ['-year_label']
        verbose_name = 'Academic Year'
        verbose_name_plural = 'Academic Years'

class Semester(models.Model):
    """Represents a semester within an academic year"""
    SEMESTER_CHOICES = [
        (1, 'Semester 1'),
        (2, 'Semester 2'),
        (3, 'Semester 3'),
        (4, 'Semester 4'),
        (5, 'Semester 5'),
        (6, 'Semester 6'),
        (7, 'Semester 7'),
        (8, 'Semester 8'),
    ]
    
    number = models.IntegerField(choices=SEMESTER_CHOICES)  # 1 to 8
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='semesters')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Semester {self.number} - {self.academic_year.year_label}"
    
    class Meta:
        db_table = 'semester'
        unique_together = ['number', 'academic_year']
        ordering = ['academic_year', 'number']

class SPBGroupSemester(models.Model):
    """Specific semester per SPB group with unique start & end dates"""
    spb_group = models.ForeignKey(SPBGroup, on_delete=models.CASCADE, related_name='group_semesters')
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='spb_group_semesters')
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.spb_group} - {self.semester}"
    
    @property
    def academic_year(self):
        return self.semester.academic_year
    
    @property
    def semester_number(self):
        return self.semester.number
    
    class Meta:
        db_table = 'spb_group_semester'
        unique_together = ['spb_group', 'semester']
        ordering = ['-semester__academic_year__year_label', 'semester__number', 'spb_group']
        verbose_name = 'SPB Group Semester'
        verbose_name_plural = 'SPB Group Semesters'
