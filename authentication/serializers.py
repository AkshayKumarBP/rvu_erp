from rest_framework import serializers
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, UserRole

class UserRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserRole
        fields = ['id', 'role', 'desc']

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True)
    role = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'email', 'password', 'password_confirm', 'role', 
                 'linked_student_usn', 'linked_faculty_id']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        
        # Validate role exists
        try:
            role = UserRole.objects.get(role=attrs['role'])
        except UserRole.DoesNotExist:
            raise serializers.ValidationError("Invalid role specified")
        
        attrs['user_role'] = role
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        role = validated_data.pop('role')
        user_role = validated_data.pop('user_role')
        
        user = User.objects.create_user(
            user_role=user_role,
            **validated_data
        )
        return user

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(request=self.context.get('request'),
                              email=email, password=password)
            
            if not user:
                raise serializers.ValidationError("Invalid credentials")
            
            if not user.is_active:
                raise serializers.ValidationError("User account is disabled")
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError("Must include email and password")

class UserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source='user_role.role', read_only=True)
    role_id = serializers.IntegerField(source='user_role.id', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'email', 'role', 'role_id', 'linked_student_usn', 
                 'linked_faculty_id', 'is_active', 'date_joined', 'last_login']

class TokenSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }
