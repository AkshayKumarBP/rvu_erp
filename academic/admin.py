from django.contrib import admin
from .models import AcademicYear, Semester, SPBGroupSemester

@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ['id', 'year_label', 'start_date', 'end_date', 'is_active', 'semesters_count']
    list_filter = ['is_active', 'start_date', 'end_date']
    search_fields = ['year_label']
    ordering = ['-year_label']
    readonly_fields = ['created_at', 'updated_at']
    
    def semesters_count(self, obj):
        return obj.semesters.count()
    semesters_count.short_description = 'Semesters'

@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ['id', 'number', 'semester_display', 'academic_year_label', 'spb_groups_count']
    list_filter = ['number', 'academic_year__year_label']
    search_fields = ['academic_year__year_label']
    ordering = ['academic_year__year_label', 'number']
    readonly_fields = ['created_at', 'updated_at']
    
    def semester_display(self, obj):
        return obj.get_number_display()
    semester_display.short_description = 'Semester'
    
    def academic_year_label(self, obj):
        return obj.academic_year.year_label
    academic_year_label.short_description = 'Academic Year'
    
    def spb_groups_count(self, obj):
        return obj.spb_group_semesters.count()
    spb_groups_count.short_description = 'SPB Groups'

@admin.register(SPBGroupSemester)
class SPBGroupSemesterAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'spb_group_name', 'semester_info', 'start_date', 
        'end_date', 'is_active', 'created_at'
    ]
    list_filter = [
        'is_active', 'semester__academic_year__year_label', 
        'semester__number', 'spb_group__school', 'start_date'
    ]
    search_fields = [
        'spb_group__school__name', 'spb_group__program__name', 
        'semester__academic_year__year_label'
    ]
    ordering = ['-semester__academic_year__year_label', 'semester__number', 'spb_group']
    readonly_fields = ['created_at', 'updated_at']
    
    def spb_group_name(self, obj):
        return str(obj.spb_group)
    spb_group_name.short_description = 'SPB Group'
    
    def semester_info(self, obj):
        return str(obj.semester)
    semester_info.short_description = 'Semester'
