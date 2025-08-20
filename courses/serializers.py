from rest_framework import serializers
from .models import (
    Course, SEEMode, CourseCategory, CourseStructure, 
    CourseOffering, FacultyAllocation
)
from students.models import StudentMapping, CourseRegistration
from academic.serializers import SPBGroupSemesterSerializer
from students.serializers import SectionSerializer
from faculty.serializers import FacultySerializer

class CourseSerializer(serializers.ModelSerializer):
    total_hours = serializers.ReadOnlyField()
    total_marks = serializers.ReadOnlyField()
    structures_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = [
            'id', 'course_code', 'course_name', 'credit', 'L', 'T', 'P',
            'CIE', 'SEE', 'description', 'prerequisites', 'learning_outcomes',
            'syllabus', 'is_active', 'total_hours', 'total_marks',
            'structures_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_structures_count(self, obj):
        return obj.structures.count()

class SEEModeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SEEMode
        fields = ['id', 'mode', 'description', 'created_at']
        read_only_fields = ['created_at']

class CourseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseCategory
        fields = ['id', 'category', 'desc', 'created_at']
        read_only_fields = ['created_at']

class CourseStructureSerializer(serializers.ModelSerializer):
    course_code = serializers.CharField(source='course.course_code', read_only=True)
    course_name = serializers.CharField(source='course.course_name', read_only=True)
    semester_info = serializers.CharField(source='spb_group_semester.__str__', read_only=True)
    category_name = serializers.CharField(source='course_category.category', read_only=True)
    see_mode_name = serializers.CharField(source='see_mode.mode', read_only=True)
    offerings_count = serializers.SerializerMethodField()
    
    class Meta:
        model = CourseStructure
        fields = [
            'id', 'spb_group_semester', 'course', 'course_category', 'see_mode',
            'is_elective', 'is_active', 'min_students', 'max_students',
            'course_code', 'course_name', 'semester_info', 'category_name',
            'see_mode_name', 'offerings_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_offerings_count(self, obj):
        return obj.offerings.count()

class CourseStructureDetailSerializer(CourseStructureSerializer):
    course = CourseSerializer(read_only=True)
    spb_group_semester = SPBGroupSemesterSerializer(read_only=True)
    course_category = CourseCategorySerializer(read_only=True)
    see_mode = SEEModeSerializer(read_only=True)
    
    class Meta(CourseStructureSerializer.Meta):
        fields = CourseStructureSerializer.Meta.fields + [
            'course', 'spb_group_semester', 'course_category', 'see_mode'
        ]

class CourseOfferingSerializer(serializers.ModelSerializer):
    course_code = serializers.CharField(source='course_structure.course.course_code', read_only=True)
    course_name = serializers.CharField(source='course_structure.course.course_name', read_only=True)
    section_name = serializers.CharField(source='section.name', read_only=True)
    semester_info = serializers.CharField(source='course_structure.spb_group_semester.__str__', read_only=True)
    is_full = serializers.ReadOnlyField()
    available_seats = serializers.ReadOnlyField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    faculty_count = serializers.SerializerMethodField()
    
    class Meta:
        model = CourseOffering
        fields = [
            'id', 'course_structure', 'section', 'max_capacity', 'current_enrollment',
            'status', 'status_display', 'registration_start', 'registration_end',
            'course_code', 'course_name', 'section_name', 'semester_info',
            'is_full', 'available_seats', 'faculty_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_faculty_count(self, obj):
        return obj.faculty_allocations.filter(is_active=True).count()

class CourseOfferingDetailSerializer(CourseOfferingSerializer):
    course_structure = CourseStructureSerializer(read_only=True)
    section = SectionSerializer(read_only=True)
    
    class Meta(CourseOfferingSerializer.Meta):
        fields = CourseOfferingSerializer.Meta.fields + ['course_structure', 'section']

class FacultyAllocationSerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)
    faculty_email = serializers.CharField(source='faculty.email', read_only=True)
    course_info = serializers.CharField(source='course_offering.__str__', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    total_hours = serializers.ReadOnlyField()
    
    class Meta:
        model = FacultyAllocation
        fields = [
            'id', 'course_offering', 'faculty', 'role', 'role_display',
            'lecture_hours', 'tutorial_hours', 'practical_hours', 'total_hours',
            'is_active', 'start_date', 'end_date', 'faculty_name', 'faculty_email',
            'course_info', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

class FacultyAllocationDetailSerializer(FacultyAllocationSerializer):
    faculty = FacultySerializer(read_only=True)
    course_offering = CourseOfferingSerializer(read_only=True)
    
    class Meta(FacultyAllocationSerializer.Meta):
        fields = FacultyAllocationSerializer.Meta.fields + ['faculty', 'course_offering']

class StudentMappingSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    student_usn = serializers.CharField(source='student.usn', read_only=True)
    course_code = serializers.CharField(source='course_offering.course_structure.course.course_code', read_only=True)
    course_name = serializers.CharField(source='course_offering.course_structure.course.course_name', read_only=True)
    
    class Meta:
        model = StudentMapping
        fields = [
            'id', 'student', 'course_offering', 'enrollment_date', 'is_active',
            'attendance_percentage', 'student_name', 'student_usn',
            'course_code', 'course_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

class CourseRegistrationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    student_usn = serializers.CharField(source='student.usn', read_only=True)
    course_code = serializers.CharField(source='course_offering.course_structure.course.course_code', read_only=True)
    course_name = serializers.CharField(source='course_offering.course_structure.course.course_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    course_type_display = serializers.CharField(source='get_course_type_display', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.name', read_only=True)
    is_approved = serializers.ReadOnlyField()
    is_active = serializers.ReadOnlyField()
    
    class Meta:
        model = CourseRegistration
        fields = [
            'id', 'student', 'course_offering', 'registration_date', 'status', 'status_display',
            'course_type', 'course_type_display', 'priority', 'remarks',
            'approved_by', 'approved_by_name', 'approved_date', 'is_approved', 'is_active',
            'student_name', 'student_usn', 'course_code', 'course_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

class CourseRegistrationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseRegistration
        fields = [
            'student', 'course_offering', 'registration_date', 'course_type',
            'priority', 'remarks'
        ]
    
    def validate(self, attrs):
        student = attrs['student']
        course_offering = attrs['course_offering']
        
        # Check if student is already registered
        if CourseRegistration.objects.filter(
            student=student, 
            course_offering=course_offering,
            status__in=['registered', 'approved']
        ).exists():
            raise serializers.ValidationError(
                "Student is already registered for this course offering"
            )
        
        # Check course capacity
        if course_offering.is_full:
            attrs['status'] = 'waitlisted'
        else:
            attrs['status'] = 'registered'
        
        return attrs

class CourseStatsSerializer(serializers.Serializer):
    """Serializer for course statistics"""
    total_courses = serializers.IntegerField()
    active_courses = serializers.IntegerField()
    total_structures = serializers.IntegerField()
    total_offerings = serializers.IntegerField()
    active_offerings = serializers.IntegerField()
    total_allocations = serializers.IntegerField()
    courses_by_category = serializers.DictField()
    courses_by_see_mode = serializers.DictField()
    avg_course_credit = serializers.FloatField()

class FacultyWorkloadSerializer(serializers.Serializer):
    """Serializer for faculty workload analysis"""
    faculty_id = serializers.IntegerField()
    faculty_name = serializers.CharField()
    total_courses = serializers.IntegerField()
    total_hours = serializers.FloatField()
    lecture_hours = serializers.FloatField()
    tutorial_hours = serializers.FloatField()
    practical_hours = serializers.FloatField()
    allocations = FacultyAllocationSerializer(many=True)
