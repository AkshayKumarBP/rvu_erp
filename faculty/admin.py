from django.contrib import admin
from .models import FacProfileGroup, Faculty

@admin.register(FacProfileGroup)
class FacProfileGroupAdmin(admin.ModelAdmin):
    list_display = ['id', 'gender', 'faculty_count', 'created_at']
    list_filter = ['gender', 'created_at']
    ordering = ['gender']
    readonly_fields = ['created_at', 'updated_at']
    
    def faculty_count(self, obj):
        return obj.faculty_members.count()
    faculty_count.short_description = 'Faculty Count'

@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'name', 'employee_id', 'email', 'school_name', 'designation',
        'full_designation', 'employment_status', 'is_active', 'date_of_joining'
    ]
    list_filter = [
        'is_active', 'is_hod', 'employment_status', 'school', 
        'fac_profile_group__gender', 'designation', 'date_of_joining'
    ]
    search_fields = ['name', 'email', 'employee_id', 'phone']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'email', 'phone', 'employee_id')
        }),
        ('Academic Information', {
            'fields': ('school', 'designation', 'department', 'is_hod')
        }),
        ('Profile Information', {
            'fields': ('fac_profile_group',)
        }),
        ('Employment Details', {
            'fields': ('employment_status', 'date_of_joining', 'experience_years', 'is_active')
        }),
        ('Qualifications', {
            'fields': ('qualification', 'specialization')
        }),
        ('Office Details', {
            'fields': ('office_room',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def school_name(self, obj):
        return obj.school.name
    school_name.short_description = 'School'
    
    def full_designation(self, obj):
        return obj.full_designation
    full_designation.short_description = 'Full Designation'
    
    # Add custom actions
    actions = ['make_active', 'make_inactive', 'set_as_hod', 'remove_hod']
    
    def make_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} faculty members marked as active.')
    make_active.short_description = 'Mark selected faculty as active'
    
    def make_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} faculty members marked as inactive.')
    make_inactive.short_description = 'Mark selected faculty as inactive'
    
    def set_as_hod(self, request, queryset):
        updated = queryset.update(is_hod=True)
        self.message_user(request, f'{updated} faculty members set as HOD.')
    set_as_hod.short_description = 'Set selected faculty as HOD'
    
    def remove_hod(self, request, queryset):
        updated = queryset.update(is_hod=False)
        self.message_user(request, f'{updated} faculty members removed from HOD position.')
    remove_hod.short_description = 'Remove HOD designation'
