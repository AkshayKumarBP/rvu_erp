from django.contrib import admin
from .models import School, Program, AdmissionBatch, SPBGroup

@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'nickname', 'spb_groups_count', 'created_at']
    search_fields = ['name', 'nickname']
    list_filter = ['created_at']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']
    
    def spb_groups_count(self, obj):
        return obj.spb_groups.count()
    spb_groups_count.short_description = 'SPB Groups'

@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'nickname', 'spb_groups_count', 'created_at']
    search_fields = ['name', 'nickname']
    list_filter = ['created_at']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']
    
    def spb_groups_count(self, obj):
        return obj.spb_groups.count()
    spb_groups_count.short_description = 'SPB Groups'

@admin.register(AdmissionBatch)
class AdmissionBatchAdmin(admin.ModelAdmin):
    list_display = ['id', 'year', 'spb_groups_count', 'created_at']
    list_filter = ['year', 'created_at']
    ordering = ['-year']
    readonly_fields = ['created_at', 'updated_at']
    
    def spb_groups_count(self, obj):
        return obj.spb_groups.count()
    spb_groups_count.short_description = 'SPB Groups'

@admin.register(SPBGroup)
class SPBGroupAdmin(admin.ModelAdmin):
    list_display = ['id', 'school_name', 'program_name', 'batch_year', 'created_at']
    list_filter = ['school', 'program', 'adm_batch__year', 'created_at']
    search_fields = ['school__name', 'program__name', 'adm_batch__year']
    ordering = ['-adm_batch__year', 'school__name', 'program__name']
    readonly_fields = ['created_at', 'updated_at']
    
    def school_name(self, obj):
        return obj.school.name
    school_name.short_description = 'School'
    
    def program_name(self, obj):
        return obj.program.name
    program_name.short_description = 'Program'
    
    def batch_year(self, obj):
        return obj.adm_batch.year
    batch_year.short_description = 'Batch Year'
