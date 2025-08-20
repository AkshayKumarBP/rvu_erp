from rest_framework import serializers
from .models import FacProfileGroup, Faculty
from institution.serializers import SchoolSerializer
from authentication.models import User

class FacProfileGroupSerializer(serializers.ModelSerializer):
    faculty_count = serializers.SerializerMethodField()
    
    class Meta:
        model = FacProfileGroup
        fields = ['id', 'gender', 'faculty_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
    
    def get_faculty_count(self, obj):
        return obj.faculty_members.count()

class FacultySerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    school_nickname = serializers.CharField(source='school.nickname', read_only=True)
    gender = serializers.CharField(source='fac_profile_group.gender', read_only=True)
    full_designation = serializers.ReadOnlyField()
    employment_status_display = serializers.CharField(source='get_employment_status_display', read_only=True)
    
    # User account information
    has_user_account = serializers.SerializerMethodField()
    user_email = serializers.SerializerMethodField()
    
    class Meta:
        model = Faculty
        fields = [
            'id', 'name', 'email', 'phone', 'school', 'fac_profile_group',
            'employee_id', 'designation', 'department', 'date_of_joining',
            'qualification', 'specialization', 'experience_years',
            'employment_status', 'employment_status_display', 'is_active', 'is_hod',
            'office_room', 'school_name', 'school_nickname', 'gender',
            'full_designation', 'has_user_account', 'user_email',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_has_user_account(self, obj):
        return User.objects.filter(linked_faculty_id=obj.id).exists()
    
    def get_user_email(self, obj):
        user = User.objects.filter(linked_faculty_id=obj.id).first()
        return user.email if user else None

class FacultyDetailSerializer(FacultySerializer):
    school = SchoolSerializer(read_only=True)
    fac_profile_group = FacProfileGroupSerializer(read_only=True)
    
    class Meta(FacultySerializer.Meta):
        fields = FacultySerializer.Meta.fields + ['school', 'fac_profile_group']

class FacultyCreateSerializer(serializers.ModelSerializer):
    # Profile group field
    gender = serializers.ChoiceField(choices=FacProfileGroup.GENDER_CHOICES)
    
    # User account creation fields (optional)
    create_user_account = serializers.BooleanField(default=False, write_only=True)
    user_password = serializers.CharField(min_length=6, write_only=True, required=False)
    
    class Meta:
        model = Faculty
        fields = [
            'name', 'email', 'phone', 'school', 'employee_id', 'designation',
            'department', 'date_of_joining', 'qualification', 'specialization',
            'experience_years', 'employment_status', 'is_active', 'is_hod',
            'office_room', 'gender', 'create_user_account', 'user_password'
        ]
    
    def create(self, validated_data):
        # Extract profile group data
        gender = validated_data.pop('gender')
        create_user_account = validated_data.pop('create_user_account', False)
        user_password = validated_data.pop('user_password', None)
        
        # Create or get profile group
        profile_group, created = FacProfileGroup.objects.get_or_create(gender=gender)
        
        # Create faculty with profile group
        validated_data['fac_profile_group'] = profile_group
        faculty = Faculty.objects.create(**validated_data)
        
        # Create user account if requested
        if create_user_account and user_password:
            from authentication.models import UserRole
            try:
                faculty_role = UserRole.objects.get(role='faculty')
                User.objects.create_user(
                    email=faculty.email,
                    password=user_password,
                    user_role=faculty_role,
                    linked_faculty_id=faculty.id
                )
            except UserRole.DoesNotExist:
                pass  # Role doesn't exist, skip user creation
        
        return faculty

class FacultyUpdateSerializer(serializers.ModelSerializer):
    # Profile group field
    gender = serializers.ChoiceField(choices=FacProfileGroup.GENDER_CHOICES, required=False)
    
    class Meta:
        model = Faculty
        fields = [
            'name', 'email', 'phone', 'school', 'employee_id', 'designation',
            'department', 'date_of_joining', 'qualification', 'specialization',
            'experience_years', 'employment_status', 'is_active', 'is_hod',
            'office_room', 'gender'
        ]
    
    def update(self, instance, validated_data):
        # Handle gender update
        gender = validated_data.pop('gender', None)
        if gender:
            profile_group, created = FacProfileGroup.objects.get_or_create(gender=gender)
            instance.fac_profile_group = profile_group
        
        # Update other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance

class FacultyStatsSerializer(serializers.Serializer):
    """Serializer for faculty statistics"""
    total_faculty = serializers.IntegerField()
    active_faculty = serializers.IntegerField()
    inactive_faculty = serializers.IntegerField()
    faculty_by_gender = serializers.DictField()
    faculty_by_school = serializers.ListField()
    faculty_by_employment_status = serializers.DictField()
    hods_count = serializers.IntegerField()
    average_experience = serializers.FloatField()

class FacultyUserAccountSerializer(serializers.Serializer):
    """Serializer for creating user accounts for faculty"""
    password = serializers.CharField(min_length=6, write_only=True)
    
    def create(self, validated_data):
        faculty = self.context['faculty']
        password = validated_data['password']
        
        from authentication.models import UserRole
        try:
            faculty_role = UserRole.objects.get(role='faculty')
            user = User.objects.create_user(
                email=faculty.email,
                password=password,
                user_role=faculty_role,
                linked_faculty_id=faculty.id
            )
            return {'user_created': True, 'email': user.email}
        except UserRole.DoesNotExist:
            return {'user_created': False, 'error': 'Faculty role not found'}
