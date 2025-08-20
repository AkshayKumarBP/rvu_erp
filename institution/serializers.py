from rest_framework import serializers
from .models import School, Program, AdmissionBatch, SPBGroup

class SchoolSerializer(serializers.ModelSerializer):
    spb_groups_count = serializers.SerializerMethodField()
    
    class Meta:
        model = School
        fields = ['id', 'name', 'nickname', 'desc', 'spb_groups_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_spb_groups_count(self, obj):
        return obj.spb_groups.count()

class ProgramSerializer(serializers.ModelSerializer):
    spb_groups_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Program
        fields = ['id', 'name', 'nickname', 'spb_groups_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_spb_groups_count(self, obj):
        return obj.spb_groups.count()

class AdmissionBatchSerializer(serializers.ModelSerializer):
    spb_groups_count = serializers.SerializerMethodField()
    
    class Meta:
        model = AdmissionBatch
        fields = ['id', 'year', 'spb_groups_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_spb_groups_count(self, obj):
        return obj.spb_groups.count()

class SPBGroupSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    school_nickname = serializers.CharField(source='school.nickname', read_only=True)
    program_name = serializers.CharField(source='program.name', read_only=True)
    program_nickname = serializers.CharField(source='program.nickname', read_only=True)
    batch_year = serializers.IntegerField(source='adm_batch.year', read_only=True)
    
    class Meta:
        model = SPBGroup
        fields = [
            'id', 'school', 'program', 'adm_batch',
            'school_name', 'school_nickname',
            'program_name', 'program_nickname',
            'batch_year',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

class SPBGroupDetailSerializer(SPBGroupSerializer):
    school = SchoolSerializer(read_only=True)
    program = ProgramSerializer(read_only=True)
    adm_batch = AdmissionBatchSerializer(read_only=True)
    
    class Meta(SPBGroupSerializer.Meta):
        fields = SPBGroupSerializer.Meta.fields + ['school', 'program', 'adm_batch']
