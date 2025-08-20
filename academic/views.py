from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count, Q
from django.utils import timezone
from .models import AcademicYear, Semester, SPBGroupSemester
from .serializers import (
    AcademicYearSerializer,
    AcademicYearDetailSerializer,
    SemesterSerializer,
    SPBGroupSemesterSerializer,
    SPBGroupSemesterDetailSerializer
)

# Academic Year Views
class AcademicYearListCreateView(generics.ListCreateAPIView):
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        # Filter current year
        is_current = self.request.query_params.get('is_current')
        if is_current is not None and is_current.lower() == 'true':
            today = timezone.now().date()
            queryset = queryset.filter(start_date__lte=today, end_date__gte=today)
        
        return queryset

class AcademicYearRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

# Semester Views
class SemesterListCreateView(generics.ListCreateAPIView):
    queryset = Semester.objects.select_related('academic_year').all()
    serializer_class = SemesterSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by academic year
        academic_year_id = self.request.query_params.get('academic_year')
        if academic_year_id:
            queryset = queryset.filter(academic_year_id=academic_year_id)
        
        # Filter by semester number
        semester_number = self.request.query_params.get('number')
        if semester_number:
            queryset = queryset.filter(number=semester_number)
        
        return queryset

class SemesterRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Semester.objects.select_related('academic_year').all()
    serializer_class = SemesterSerializer
    permission_classes = [permissions.IsAuthenticated]

# SPB Group Semester Views
class SPBGroupSemesterListCreateView(generics.ListCreateAPIView):
    queryset = SPBGroupSemester.objects.select_related(
        'spb_group__school', 'spb_group__program', 'spb_group__adm_batch',
        'semester__academic_year'
    ).all()
    serializer_class = SPBGroupSemesterSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by SPB group
        spb_group_id = self.request.query_params.get('spb_group')
        if spb_group_id:
            queryset = queryset.filter(spb_group_id=spb_group_id)
        
        # Filter by semester
        semester_id = self.request.query_params.get('semester')
        if semester_id:
            queryset = queryset.filter(semester_id=semester_id)
        
        # Filter by academic year
        academic_year_id = self.request.query_params.get('academic_year')
        if academic_year_id:
            queryset = queryset.filter(semester__academic_year_id=academic_year_id)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        # Filter by school
        school_id = self.request.query_params.get('school')
        if school_id:
            queryset = queryset.filter(spb_group__school_id=school_id)
        
        return queryset

class SPBGroupSemesterRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SPBGroupSemester.objects.select_related(
        'spb_group__school', 'spb_group__program', 'spb_group__adm_batch',
        'semester__academic_year'
    ).all()
    serializer_class = SPBGroupSemesterDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def academic_stats(request):
    """Get academic calendar statistics"""
    today = timezone.now().date()
    
    stats = {
        'academic_years_count': AcademicYear.objects.count(),
        'semesters_count': Semester.objects.count(),
        'spb_group_semesters_count': SPBGroupSemester.objects.count(),
        'active_academic_years': AcademicYear.objects.filter(is_active=True).count(),
        'current_academic_year': None,
        'active_spb_group_semesters': SPBGroupSemester.objects.filter(is_active=True).count(),
        'academic_years_by_status': {
            'active': AcademicYear.objects.filter(is_active=True).count(),
            'inactive': AcademicYear.objects.filter(is_active=False).count()
        },
        'semesters_by_academic_year': list(
            AcademicYear.objects.annotate(
                semesters_count=Count('semesters')
            ).values('year_label', 'semesters_count')[:5]
        )
    }
    
    # Get current academic year
    current_year = AcademicYear.objects.filter(
        start_date__lte=today, 
        end_date__gte=today
    ).first()
    
    if current_year:
        stats['current_academic_year'] = {
            'id': current_year.id,
            'year_label': current_year.year_label,
            'start_date': current_year.start_date,
            'end_date': current_year.end_date
        }
    
    return Response(stats)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def set_active_academic_year(request, pk):
    """Set an academic year as active (and deactivate others)"""
    try:
        academic_year = AcademicYear.objects.get(pk=pk)
        
        # Deactivate all other academic years
        AcademicYear.objects.update(is_active=False)
        
        # Activate the selected year
        academic_year.is_active = True
        academic_year.save()
        
        return Response({
            'message': f'Academic year {academic_year.year_label} set as active',
            'academic_year': AcademicYearSerializer(academic_year).data
        })
    
    except AcademicYear.DoesNotExist:
        return Response(
            {'error': 'Academic year not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
