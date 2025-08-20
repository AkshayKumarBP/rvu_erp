from django.contrib import admin
from .models import (
    StdProfileGroup, Section, Student, SectionHistory, StudentSemesterMap,
    StudentMapping, CourseRegistration
)

@admin.register(StdProfileGroup)
class StdProfileGroupAdmin(admin.ModelAdmin):
    list_display = ['id', 'gender', 'join_year', 'phone', 'students_count', 'created_at']
    list_filter = ['gender', 'join_year', 'created_at']
    search_fields = ['phone']
    ordering = ['-join_year', 'gender']
    readonly_fields = ['created_at', 'updated_at']
    
    def students_count(self, obj):
        return obj.students.count()
    students_count.short_description = 'Students'

@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description', 'capacity', 'current_strength', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']
    
    def current_strength(self, obj):
        return obj.current_strength
    current_strength.short_description = 'Current Strength'

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = [
        'usn', 'name', 'email', 'spb_group_info', 'current_section_name',
        'current_semester', 'is_active', 'admission_date'
    ]
    list_filter = [
        'is_active', 'spb_group__school', 'spb_group__program', 
        'spb_group__adm_batch__year', 'current_section', 'std_profile_group__gender'
    ]
    search_fields = ['usn', 'name', 'email']
    ordering = ['usn']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('usn', 'name', 'email', 'is_active')
        }),
        ('Academic Information', {
            'fields': ('spb_group', 'current_spb_group_semester', 'current_section')
        }),
        ('Profile Information', {
            'fields': ('std_profile_group',)
        }),
        ('Dates', {
            'fields': ('admission_date', 'graduation_date', 'created_at', 'updated_at')
        })
    )
    
    def spb_group_info(self, obj):
        return str(obj.spb_group)
    spb_group_info.short_description = 'SPB Group'
    
    def current_section_name(self, obj):
        return obj.current_section.name if obj.current_section else 'N/A'
    current_section_name.short_description = 'Section'
    
    def current_semester(self, obj):
        return obj.current_semester_number or 'N/A'
    current_semester.short_description = 'Current Semester'

@admin.register(SectionHistory)
class SectionHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'student_usn', 'student_name', 'section_name',
        'semester_info', 'updated_on', 'created_at'
    ]
    list_filter = [
        'section', 'spb_group_semester__semester__academic_year',
        'spb_group_semester__semester__number', 'updated_on'
    ]
    search_fields = ['student__usn', 'student__name', 'reason']
    ordering = ['-updated_on', 'student__usn']
    readonly_fields = ['created_at']
    
    def student_usn(self, obj):
        return obj.student.usn
    student_usn.short_description = 'Student USN'
    
    def student_name(self, obj):
        return obj.student.name
    student_name.short_description = 'Student Name'
    
    def section_name(self, obj):
        return obj.section.name
    section_name.short_description = 'Section'
    
    def semester_info(self, obj):
        return str(obj.spb_group_semester)
    semester_info.short_description = 'Semester'

@admin.register(StudentSemesterMap)
class StudentSemesterMapAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'student_usn', 'student_name', 'semester_info',
        'status', 'is_promoted', 'cgpa', 'sgpa', 'enrollment_date'
    ]
    list_filter = [
        'status', 'is_promoted', 'spb_group_semester__semester__academic_year',
        'spb_group_semester__semester__number', 'enrollment_date'
    ]
    search_fields = ['student__usn', 'student__name', 'remarks']
    ordering = ['-spb_group_semester__semester__academic_year__year_label', 
               'spb_group_semester__semester__number', 'student__usn']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Student & Semester', {
            'fields': ('student', 'spb_group_semester')
        }),
        ('Status & Promotion', {
            'fields': ('status', 'is_promoted', 'remarks')
        }),
        ('Academic Performance', {
            'fields': ('cgpa', 'sgpa')
        }),
        ('Dates', {
            'fields': ('enrollment_date', 'completion_date', 'created_at', 'updated_at')
        })
    )
    
    def student_usn(self, obj):
        return obj.student.usn
    student_usn.short_description = 'Student USN'
    
    def student_name(self, obj):
        return obj.student.name
    student_name.short_description = 'Student Name'
    
    def semester_info(self, obj):
        return str(obj.spb_group_semester)
    semester_info.short_description = 'Semester'
