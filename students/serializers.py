from rest_framework import serializers
from .models import StdProfileGroup, Section, Student, SectionHistory, StudentSemesterMap
from institution.serializers import SPBGroupSerializer
from academic.serializers import SPBGroupSemesterSerializer

class StdProfileGroupSerializer(serializers.ModelSerializer):
    students_count = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    
    class Meta:
        model = StdProfileGroup
        fields = [
            'id', 'phone', 'dob', 'gender', 'join_year', 'address',
            'students_count', 'age', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_students_count(self, obj):
        return obj.students.count()
    
    def get_age(self, obj):
        if obj.dob:
            from django.utils import timezone
            today = timezone.now().date()
            return today.year - obj.dob.year - ((today.month, today.day) < (obj.dob.month, obj.dob.day))
        return None

class SectionSerializer(serializers.ModelSerializer):
    current_strength = serializers.ReadOnlyField()
    
    class Meta:
        model = Section
        fields = [
            'id', 'name', 'description', 'capacity', 'current_strength',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

class StudentSerializer(serializers.ModelSerializer):
    spb_group_name = serializers.CharField(source='spb_group.__str__', read_only=True)
    current_semester_number = serializers.ReadOnlyField()
    current_section_name = serializers.CharField(source='current_section.name', read_only=True)
    school_name = serializers.CharField(source='spb_group.school.name', read_only=True)
    program_name = serializers.CharField(source='spb_group.program.name', read_only=True)
    batch_year = serializers.IntegerField(source='spb_group.adm_batch.year', read_only=True)
    
    # Profile information
    phone = serializers.CharField(source='std_profile_group.phone', read_only=True)
    gender = serializers.CharField(source='std_profile_group.gender', read_only=True)
    dob = serializers.DateField(source='std_profile_group.dob', read_only=True)
    
    class Meta:
        model = Student
        fields = [
            'usn', 'name', 'email', 'spb_group', 'current_spb_group_semester',
            'current_section', 'std_profile_group', 'is_active', 'admission_date',
            'graduation_date', 'spb_group_name', 'current_semester_number',
            'current_section_name', 'school_name', 'program_name', 'batch_year',
            'phone', 'gender', 'dob', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

class StudentDetailSerializer(StudentSerializer):
    spb_group = SPBGroupSerializer(read_only=True)
    current_spb_group_semester = SPBGroupSemesterSerializer(read_only=True)
    current_section = SectionSerializer(read_only=True)
    std_profile_group = StdProfileGroupSerializer(read_only=True)
    
    class Meta(StudentSerializer.Meta):
        fields = StudentSerializer.Meta.fields + [
            'spb_group', 'current_spb_group_semester', 'current_section', 'std_profile_group'
        ]

class StudentCreateSerializer(serializers.ModelSerializer):
    # Profile group fields
    phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    dob = serializers.DateField(required=False, allow_null=True)
    gender = serializers.ChoiceField(choices=StdProfileGroup._meta.get_field('gender').choices)
    join_year = serializers.IntegerField()
    address = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = Student
        fields = [
            'usn', 'name', 'email', 'spb_group', 'current_spb_group_semester',
            'current_section', 'is_active', 'admission_date', 'graduation_date',
            # Profile fields
            'phone', 'dob', 'gender', 'join_year', 'address'
        ]
    
    def create(self, validated_data):
        # Extract profile group data
        profile_data = {
            'phone': validated_data.pop('phone', ''),
            'dob': validated_data.pop('dob', None),
            'gender': validated_data.pop('gender'),
            'join_year': validated_data.pop('join_year'),
            'address': validated_data.pop('address', ''),
        }
        
        # Create or get profile group
        profile_group, created = StdProfileGroup.objects.get_or_create(**profile_data)
        
        # Create student with profile group
        validated_data['std_profile_group'] = profile_group
        student = Student.objects.create(**validated_data)
        
        return student

class SectionHistorySerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    student_usn = serializers.CharField(source='student.usn', read_only=True)
    section_name = serializers.CharField(source='section.name', read_only=True)
    semester_info = serializers.CharField(source='spb_group_semester.__str__', read_only=True)
    
    class Meta:
        model = SectionHistory
        fields = [
            'id', 'student', 'section', 'spb_group_semester', 'updated_on',
            'reason', 'student_name', 'student_usn', 'section_name',
            'semester_info', 'created_at'
        ]
        read_only_fields = ['created_at']

class StudentSemesterMapSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)
    student_usn = serializers.CharField(source='student.usn', read_only=True)
    semester_info = serializers.CharField(source='spb_group_semester.__str__', read_only=True)
    semester_number = serializers.IntegerField(source='spb_group_semester.semester.number', read_only=True)
    academic_year = serializers.CharField(source='spb_group_semester.semester.academic_year.year_label', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = StudentSemesterMap
        fields = [
            'id', 'student', 'spb_group_semester', 'is_promoted', 'remarks',
            'cgpa', 'sgpa', 'status', 'enrollment_date', 'completion_date',
            'student_name', 'student_usn', 'semester_info', 'semester_number',
            'academic_year', 'status_display', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

class StudentSemesterMapDetailSerializer(StudentSemesterMapSerializer):
    student = StudentSerializer(read_only=True)
    spb_group_semester = SPBGroupSemesterSerializer(read_only=True)
    
    class Meta(StudentSemesterMapSerializer.Meta):
        fields = StudentSemesterMapSerializer.Meta.fields + [
            'student', 'spb_group_semester'
        ]

class StudentProgressSerializer(serializers.ModelSerializer):
    """Serializer for student academic progress overview"""
    semester_maps = StudentSemesterMapSerializer(many=True, read_only=True)
    current_cgpa = serializers.SerializerMethodField()
    total_semesters = serializers.SerializerMethodField()
    completed_semesters = serializers.SerializerMethodField()
    
    class Meta:
        model = Student
        fields = [
            'usn', 'name', 'email', 'spb_group', 'current_semester_number',
            'current_cgpa', 'total_semesters', 'completed_semesters',
            'semester_maps'
        ]
    
    def get_current_cgpa(self, obj):
        latest_map = obj.semester_maps.filter(cgpa__isnull=False).order_by(
            '-spb_group_semester__semester__academic_year__year_label',
            '-spb_group_semester__semester__number'
        ).first()
        return latest_map.cgpa if latest_map else None
    
    def get_total_semesters(self, obj):
        return obj.semester_maps.count()
    
    def get_completed_semesters(self, obj):
        return obj.semester_maps.filter(status__in=['promoted', 'completed']).count()
