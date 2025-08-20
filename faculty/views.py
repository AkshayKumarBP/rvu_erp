from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count, Q, Avg
from django.shortcuts import get_object_or_404
from .models import FacProfileGroup, Faculty
from .serializers import (
    FacProfileGroupSerializer,
    FacultySerializer,
    FacultyDetailSerializer,
    FacultyCreateSerializer,
    FacultyUpdateSerializer,
    FacultyStatsSerializer,
    FacultyUserAccountSerializer
)

# Faculty Profile Group Views
class FacProfileGroupListCreateView(generics.ListCreateAPIView):
    queryset = FacProfileGroup.objects.all()
    serializer_class = FacProfileGroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by gender
        gender = self.request.query_params.get('gender')
        if gender:
            queryset = queryset.filter(gender=gender)
        
        return queryset

class FacProfileGroupRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = FacProfileGroup.objects.all()
    serializer_class = FacProfileGroupSerializer
    permission_classes = [permissions.IsAuthenticated]

# Faculty Views
class FacultyListCreateView(generics.ListCreateAPIView):
    queryset = Faculty.objects.select_related('school', 'fac_profile_group').all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return FacultyCreateSerializer
        return FacultySerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        # Filter by school
        school_id = self.request.query_params.get('school')
        if school_id:
            queryset = queryset.filter(school_id=school_id)
        
        # Filter by employment status
        employment_status = self.request.query_params.get('employment_status')
        if employment_status:
            queryset = queryset.filter(employment_status=employment_status)
        
        # Filter by gender
        gender = self.request.query_params.get('gender')
        if gender:
            queryset = queryset.filter(fac_profile_group__gender=gender)
        
        # Filter by HOD status
        is_hod = self.request.query_params.get('is_hod')
        if is_hod is not None:
            is_hod = is_hod.lower() == 'true'
            queryset = queryset.filter(is_hod=is_hod)
        
        # Filter by designation
        designation = self.request.query_params.get('designation')
        if designation:
            queryset = queryset.filter(designation__icontains=designation)
        
        # Filter by department
        department = self.request.query_params.get('department')
        if department:
            queryset = queryset.filter(department__icontains=department)
        
        # Search by name, email, or employee ID
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(email__icontains=search) | 
                Q(employee_id__icontains=search)
            )
        
        return queryset

class FacultyRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Faculty.objects.select_related('school', 'fac_profile_group').all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return FacultyUpdateSerializer
        return FacultyDetailSerializer

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def faculty_stats(request):
    """Get faculty management statistics"""
    stats = {
        'total_faculty': Faculty.objects.count(),
        'active_faculty': Faculty.objects.filter(is_active=True).count(),
        'inactive_faculty': Faculty.objects.filter(is_active=False).count(),
        'hods_count': Faculty.objects.filter(is_hod=True).count(),
        
        # Faculty by gender
        'faculty_by_gender': dict(
            FacProfileGroup.objects.values('gender').annotate(
                count=Count('faculty_members')
            ).values_list('gender', 'count')
        ),
        
        # Faculty by school
        'faculty_by_school': list(
            Faculty.objects.values('school__name', 'school__nickname').annotate(
                count=Count('id')
            ).values('school__name', 'school__nickname', 'count')[:10]
        ),
        
        # Faculty by employment status
        'faculty_by_employment_status': dict(
            Faculty.objects.values('employment_status').annotate(
                count=Count('id')
            ).values_list('employment_status', 'count')
        ),
        
        # Average experience
        'average_experience': Faculty.objects.aggregate(
            avg_exp=Avg('experience_years')
        )['avg_exp'] or 0,
        
        # Faculty with user accounts
        'faculty_with_accounts': Faculty.objects.exclude(
            linked_users__isnull=True
        ).count() if hasattr(Faculty, 'linked_users') else 0,
        
        # Recent faculty additions
        'recent_faculty': list(
            Faculty.objects.order_by('-created_at')[:5].values(
                'id', 'name', 'designation', 'school__name', 'created_at'
            )
        )
    }
    
    return Response(stats)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_faculty_user_account(request, pk):
    """Create user account for a faculty member"""
    try:
        faculty = Faculty.objects.get(pk=pk)
        
        # Check if user account already exists
        from authentication.models import User
        if User.objects.filter(linked_faculty_id=faculty.id).exists():
            return Response(
                {'error': 'User account already exists for this faculty'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = FacultyUserAccountSerializer(
            data=request.data,
            context={'faculty': faculty}
        )
        
        if serializer.is_valid():
            result = serializer.save()
            if result.get('user_created'):
                return Response({
                    'message': 'User account created successfully',
                    'email': result['email']
                })
            else:
                return Response(
                    {'error': result.get('error', 'Failed to create user account')},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    except Faculty.DoesNotExist:
        return Response(
            {'error': 'Faculty not found'},
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def set_hod(request, pk):
    """Set or unset faculty as Head of Department"""
    try:
        faculty = Faculty.objects.get(pk=pk)
        is_hod = request.data.get('is_hod', False)
        
        # If setting as HOD, unset other HODs in the same school/department
        if is_hod:
            Faculty.objects.filter(
                school=faculty.school,
                department=faculty.department,
                is_hod=True
            ).update(is_hod=False)
        
        faculty.is_hod = is_hod
        faculty.save()
        
        return Response({
            'message': f'Faculty {"set as" if is_hod else "removed as"} HOD',
            'faculty': FacultySerializer(faculty).data
        })
    
    except Faculty.DoesNotExist:
        return Response(
            {'error': 'Faculty not found'},
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def faculty_by_school(request, school_id):
    """Get all faculty members of a specific school"""
    faculty_members = Faculty.objects.filter(
        school_id=school_id,
        is_active=True
    ).select_related('fac_profile_group')
    
    serializer = FacultySerializer(faculty_members, many=True)
    return Response({
        'count': faculty_members.count(),
        'faculty': serializer.data
    })

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def hods_list(request):
    """Get list of all HODs"""
    hods = Faculty.objects.filter(
        is_hod=True,
        is_active=True
    ).select_related('school', 'fac_profile_group')
    
    serializer = FacultySerializer(hods, many=True)
    return Response({
        'count': hods.count(),
        'hods': serializer.data
    })
