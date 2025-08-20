from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

class UserRole(models.Model):
    """User roles: admin, faculty, student"""
    role = models.CharField(max_length=50, unique=True)
    desc = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.role
    
    class Meta:
        db_table = 'user_roles'

class CustomUserManager(BaseUserManager):
    """Custom user manager for the User model"""
    
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
            
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    """Custom User model based on user_login table schema"""
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=255)  # This will store the actual hash
    user_role = models.ForeignKey(UserRole, on_delete=models.CASCADE, related_name='users')
    linked_student_usn = models.CharField(max_length=20, blank=True, null=True)
    linked_faculty_id = models.IntegerField(blank=True, null=True)
    
    # Additional fields for Django's built-in functionality
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(blank=True, null=True)
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    def save(self, *args, **kwargs):
        # Store the hashed password in both password and password_hash fields
        if self.password:
            self.password_hash = self.password
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.email
    
    @property
    def role_name(self):
        return self.user_role.role if self.user_role else None
    
    @property
    def is_admin(self):
        return self.user_role.role == 'admin' if self.user_role else False
    
    @property
    def is_faculty_user(self):
        return self.user_role.role == 'faculty' if self.user_role else False
    
    @property
    def is_student_user(self):
        return self.user_role.role == 'student' if self.user_role else False
    
    class Meta:
        db_table = 'user_login'
