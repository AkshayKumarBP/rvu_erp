from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserRole

@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ['id', 'role', 'desc']
    search_fields = ['role']
    ordering = ['role']

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['id', 'email', 'role_name', 'is_active', 'is_staff', 'date_joined']
    list_filter = ['user_role', 'is_active', 'is_staff', 'is_superuser']
    search_fields = ['email', 'linked_student_usn']
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Role & Links', {'fields': ('user_role', 'linked_student_usn', 'linked_faculty_id')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'user_role', 'password1', 'password2', 'linked_student_usn', 'linked_faculty_id'),
        }),
    )
    
    readonly_fields = ['date_joined', 'last_login']
    
    def role_name(self, obj):
        return obj.role_name
    role_name.short_description = 'Role'
