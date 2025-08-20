from rest_framework import serializers
from .models import AcademicYear, Semester, SPBGroupSemester
from institution.serializers import SPBGroupSerializer

class AcademicYearSerializer(serializers.ModelSerializer):
    semesters_count = serializers.SerializerMethodField()
    is_current = serializers.SerializerMethodField()
    
    class Meta:
        model = AcademicYear
        fields = [
            'id', 'year_label', 'start_date', 'end_date', 
            'is_active', 'is_current', 'semesters_count', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_semesters_count(self, obj):
        return obj.semesters.count()
    
    def get_is_current(self, obj):
        from django.utils import timezone
        today = timezone.now().date()
        return obj.start_date <= today <= obj.end_date

class SemesterSerializer(serializers.ModelSerializer):
    academic_year_label = serializers.CharField(source='academic_year.year_label', read_only=True)
    semester_display = serializers.CharField(source='get_number_display', read_only=True)
    spb_group_semesters_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Semester
        fields = [
            'id', 'number', 'semester_display', 'academic_year', 'academic_year_label',
            'spb_group_semesters_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_spb_group_semesters_count(self, obj):
        return obj.spb_group_semesters.count()

class SPBGroupSemesterSerializer(serializers.ModelSerializer):
    spb_group_name = serializers.SerializerMethodField()
    semester_name = serializers.CharField(source='semester.__str__', read_only=True)
    semester_number = serializers.IntegerField(source='semester.number', read_only=True)
    academic_year_label = serializers.CharField(source='semester.academic_year.year_label', read_only=True)
    school_name = serializers.CharField(source='spb_group.school.name', read_only=True)
    program_name = serializers.CharField(source='spb_group.program.name', read_only=True)
    batch_year = serializers.IntegerField(source='spb_group.adm_batch.year', read_only=True)
    
    class Meta:
        model = SPBGroupSemester
        fields = [
            'id', 'spb_group', 'semester', 'start_date', 'end_date', 'is_active',
            'spb_group_name', 'semester_name', 'semester_number', 'academic_year_label',
            'school_name', 'program_name', 'batch_year',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_spb_group_name(self, obj):
        return str(obj.spb_group)

class SPBGroupSemesterDetailSerializer(SPBGroupSemesterSerializer):
    spb_group = SPBGroupSerializer(read_only=True)
    semester = SemesterSerializer(read_only=True)
    
    class Meta(SPBGroupSemesterSerializer.Meta):
        fields = SPBGroupSemesterSerializer.Meta.fields + ['spb_group', 'semester']

class AcademicYearDetailSerializer(AcademicYearSerializer):
    semesters = SemesterSerializer(many=True, read_only=True)
    
    class Meta(AcademicYearSerializer.Meta):
        fields = AcademicYearSerializer.Meta.fields + ['semesters']
