from django.contrib import admin
from django.utils import timezone
from .models import (
    Course, SEEMode, CourseCategory, CourseStructure,
    CourseOffering, FacultyAllocation
)
from students.models import StudentMapping, CourseRegistration

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = [
        'course_code', 'course_name', 'credit', 'total_hours', 'total_marks',
        'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'credit', 'created_at']
    search_fields = ['course_code', 'course_name']
    ordering = ['course_code']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('course_code', 'course_name', 'description', 'is_active')
        }),
        ('Credit Structure', {
            'fields': ('credit', 'L', 'T', 'P')
        }),
        ('Evaluation', {
            'fields': ('CIE', 'SEE')
        }),
        ('Academic Details', {
            'fields': ('prerequisites', 'learning_outcomes', 'syllabus')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(SEEMode)
class SEEModeAdmin(admin.ModelAdmin):
    list_display = ['id', 'mode', 'description', 'created_at']
    search_fields = ['mode']
    ordering = ['mode']
    readonly_fields = ['created_at']

@admin.register(CourseCategory)
class CourseCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'category', 'desc', 'created_at']
    search_fields = ['category']
    ordering = ['category']
    readonly_fields = ['created_at']

@admin.register(CourseStructure)
class CourseStructureAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'course_code', 'semester_info', 'category_name',
        'is_elective', 'is_active', 'offerings_count'
    ]
    list_filter = [
        'is_elective', 'is_active', 'course_category',
        'spb_group_semester__semester__academic_year',
        'spb_group_semester__semester__number'
    ]
    search_fields = ['course__course_code', 'course__course_name']
    ordering = ['spb_group_semester', 'course__course_code']
    readonly_fields = ['created_at', 'updated_at']
    
    def course_code(self, obj):
        return obj.course.course_code
    course_code.short_description = 'Course Code'
    
    def semester_info(self, obj):
        return str(obj.spb_group_semester)
    semester_info.short_description = 'Semester'
    
    def category_name(self, obj):
        return obj.course_category.category
    category_name.short_description = 'Category'
    
    def offerings_count(self, obj):
        return obj.offerings.count()
    offerings_count.short_description = 'Offerings'

@admin.register(CourseOffering)
class CourseOfferingAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'course_code', 'section_name', 'max_capacity',
        'current_enrollment', 'available_seats', 'status', 'faculty_count'
    ]
    list_filter = [
        'status', 'section',
        'course_structure__spb_group_semester__semester__academic_year'
    ]
    search_fields = [
        'course_structure__course__course_code',
        'course_structure__course__course_name'
    ]
    ordering = ['course_structure', 'section']
    readonly_fields = ['created_at', 'updated_at']
    
    def course_code(self, obj):
        return obj.course_structure.course.course_code
    course_code.short_description = 'Course'
    
    def section_name(self, obj):
        return obj.section.name if obj.section else 'All'
    section_name.short_description = 'Section'
    
    def available_seats(self, obj):
        return obj.available_seats
    available_seats.short_description = 'Available'
    
    def faculty_count(self, obj):
        return obj.faculty_allocations.filter(is_active=True).count()
    faculty_count.short_description = 'Faculty'

@admin.register(FacultyAllocation)
class FacultyAllocationAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'faculty_name', 'course_info', 'role', 'total_hours',
        'is_active', 'start_date', 'end_date'
    ]
    list_filter = [
        'role', 'is_active',
        'course_offering__course_structure__spb_group_semester__semester__academic_year',
        'faculty__school'
    ]
    search_fields = ['faculty__name', 'faculty__email']
    ordering = ['course_offering', 'faculty__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Assignment', {
            'fields': ('course_offering', 'faculty', 'role')
        }),
        ('Workload', {
            'fields': ('lecture_hours', 'tutorial_hours', 'practical_hours')
        }),
        ('Status & Duration', {
            'fields': ('is_active', 'start_date', 'end_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def faculty_name(self, obj):
        return obj.faculty.name
    faculty_name.short_description = 'Faculty'
    
    def course_info(self, obj):
        return str(obj.course_offering)
    course_info.short_description = 'Course Offering'

@admin.register(StudentMapping)
class StudentMappingAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'student_usn', 'student_name', 'course_code',
        'attendance_percentage', 'is_active', 'enrollment_date'
    ]
    list_filter = [
        'is_active',
        'course_offering__course_structure__spb_group_semester__semester__academic_year'
    ]
    search_fields = ['student__usn', 'student__name']
    ordering = ['student__usn', 'course_offering']
    readonly_fields = ['created_at', 'updated_at']
    
    def student_usn(self, obj):
        return obj.student.usn
    student_usn.short_description = 'USN'
    
    def student_name(self, obj):
        return obj.student.name
    student_name.short_description = 'Student Name'
    
    def course_code(self, obj):
        return obj.course_offering.course_structure.course.course_code
    course_code.short_description = 'Course'

@admin.register(CourseRegistration)
class CourseRegistrationAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'student_usn', 'student_name', 'course_code',
        'course_type', 'status', 'priority', 'registration_date'
    ]
    list_filter = [
        'status', 'course_type',
        'course_offering__course_structure__spb_group_semester__semester__academic_year'
    ]
    search_fields = ['student__usn', 'student__name']
    ordering = ['-registration_date', 'student__usn']
    readonly_fields = ['created_at', 'updated_at']
    
    actions = ['approve_registrations', 'reject_registrations']
    
    def student_usn(self, obj):
        return obj.student.usn
    student_usn.short_description = 'USN'
    
    def student_name(self, obj):
        return obj.student.name
    student_name.short_description = 'Student Name'
    
    def course_code(self, obj):
        return obj.course_offering.course_structure.course.course_code
    course_code.short_description = 'Course'
    
    def approve_registrations(self, request, queryset):
        updated = queryset.filter(status='registered').update(
            status='approved',
            approved_date=timezone.now()
        )
        self.message_user(request, f'{updated} registrations approved.')
    approve_registrations.short_description = 'Approve selected registrations'
    
    def reject_registrations(self, request, queryset):
        updated = queryset.filter(status='registered').update(status='dropped')
        self.message_user(request, f'{updated} registrations rejected.')
    reject_registrations.short_description = 'Reject selected registrations'
