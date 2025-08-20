from django.db import models

class School(models.Model):
    """Represents a school/department within the institution"""
    name = models.CharField(max_length=255)
    nickname = models.CharField(max_length=100)
    desc = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.nickname})"
    
    class Meta:
        db_table = 'school'
        ordering = ['name']

class Program(models.Model):
    """Represents academic programs (e.g., B.Tech, M.Tech, etc.)"""
    name = models.CharField(max_length=255)
    nickname = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.nickname})"
    
    class Meta:
        db_table = 'program'
        ordering = ['name']

class AdmissionBatch(models.Model):
    """Represents admission batches by year"""
    year = models.IntegerField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Batch {self.year}"
    
    class Meta:
        db_table = 'adm_batch'
        ordering = ['-year']
        verbose_name = 'Admission Batch'
        verbose_name_plural = 'Admission Batches'

class SPBGroup(models.Model):
    """School-Program-Batch Group - Represents a specific combination"""
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='spb_groups')
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='spb_groups')
    adm_batch = models.ForeignKey(AdmissionBatch, on_delete=models.CASCADE, related_name='spb_groups')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.school.nickname}-{self.program.nickname}-{self.adm_batch.year}"
    
    class Meta:
        db_table = 'spb_group'
        unique_together = ['school', 'program', 'adm_batch']
        ordering = ['-adm_batch__year', 'school__name', 'program__name']
        verbose_name = 'SPB Group'
        verbose_name_plural = 'SPB Groups'
