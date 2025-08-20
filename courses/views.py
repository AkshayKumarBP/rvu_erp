from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count, Q, Avg, Sum, F
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import models
from .models import (
    Course, SEEMode, CourseCategory, CourseStructure,
    CourseOffering, FacultyAllocation
)
from students.models import StudentMapping, CourseRegistration
from .serializers import (
    CourseSerializer, SEEModeSerializer, CourseCategorySerializer,
    CourseStructureSerializer, CourseStructureDetailSerializer,
    CourseOfferingSerializer, CourseOfferingDetailSerializer,
    FacultyAllocationSerializer, FacultyAllocationDetailSerializer,
    StudentMappingSerializer, CourseRegistrationSerializer,
    CourseRegistrationCreateSerializer, FacultyWorkloadSerializer
)

# Course Views
class CourseListCreateView(generics.ListCreateAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        # Search by course code or name
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(course_code__icontains=search) | 
                Q(course_name__icontains=search)
            )
        
        # Filter by credit range
        min_credit = self.request.query_params.get('min_credit')
        max_credit = self.request.query_params.get('max_credit')
        if min_credit:
            queryset = queryset.filter(credit__gte=min_credit)
        if max_credit:
            queryset = queryset.filter(credit__lte=max_credit)
        
        return queryset

class CourseRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]

# SEE Mode Views
class SEEModeListCreateView(generics.ListCreateAPIView):
    queryset = SEEMode.objects.all()
    serializer_class = SEEModeSerializer
    permission_classes = [permissions.IsAuthenticated]

class SEEModeRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SEEMode.objects.all()
    serializer_class = SEEModeSerializer
    permission_classes = [permissions.IsAuthenticated]

# Course Category Views
class CourseCategoryListCreateView(generics.ListCreateAPIView):
    queryset = CourseCategory.objects.all()
    serializer_class = CourseCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

class CourseCategoryRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseCategory.objects.all()
    serializer_class = CourseCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

# Course Structure Views
class CourseStructureListCreateView(generics.ListCreateAPIView):
    queryset = CourseStructure.objects.select_related(
        'course', 'spb_group_semester__semester__academic_year',
        'course_category', 'see_mode'
    ).all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return CourseStructureSerializer
        return CourseStructureSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        # Filter by elective status
        is_elective = self.request.query_params.get('is_elective')
        if is_elective is not None:
            is_elective = is_elective.lower() == 'true'
            queryset = queryset.filter(is_elective=is_elective)
        
        # Filter by semester
        semester_id = self.request.query_params.get('semester')
        if semester_id:
            queryset = queryset.filter(spb_group_semester__semester_id=semester_id)
        
        # Filter by SPB group semester
        spb_group_semester_id = self.request.query_params.get('spb_group_semester')
        if spb_group_semester_id:
            queryset = queryset.filter(spb_group_semester_id=spb_group_semester_id)
        
        # Filter by course category
        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(course_category_id=category_id)
        
        return queryset

class CourseStructureRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseStructure.objects.select_related(
        'course', 'spb_group_semester__semester__academic_year',
        'course_category', 'see_mode'
    ).all()
    serializer_class = CourseStructureDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

# Course Offering Views
class CourseOfferingListCreateView(generics.ListCreateAPIView):
    queryset = CourseOffering.objects.select_related(
        'course_structure__course', 'section'
    ).all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return CourseOfferingSerializer
        return CourseOfferingSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by status
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by section
        section_id = self.request.query_params.get('section')
        if section_id:
            queryset = queryset.filter(section_id=section_id)
        
        # Filter by course structure
        structure_id = self.request.query_params.get('structure')
        if structure_id:
            queryset = queryset.filter(course_structure_id=structure_id)
        
        # Filter by available capacity
        has_capacity = self.request.query_params.get('has_capacity')
        if has_capacity is not None and has_capacity.lower() == 'true':
            queryset = queryset.filter(current_enrollment__lt=models.F('max_capacity'))
        
        return queryset

class CourseOfferingRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseOffering.objects.select_related(
        'course_structure__course', 'section'
    ).all()
    serializer_class = CourseOfferingDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

# Faculty Allocation Views
class FacultyAllocationListCreateView(generics.ListCreateAPIView):
    queryset = FacultyAllocation.objects.select_related(
        'faculty', 'course_offering__course_structure__course'
    ).all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return FacultyAllocationSerializer
        return FacultyAllocationSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by faculty
        faculty_id = self.request.query_params.get('faculty')
        if faculty_id:
            queryset = queryset.filter(faculty_id=faculty_id)
        
        # Filter by course offering
        offering_id = self.request.query_params.get('offering')
        if offering_id:
            queryset = queryset.filter(course_offering_id=offering_id)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        # Filter by role
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        
        return queryset

class FacultyAllocationRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = FacultyAllocation.objects.select_related(
        'faculty', 'course_offering__course_structure__course'
    ).all()
    serializer_class = FacultyAllocationDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

# Student Mapping Views
class StudentMappingListCreateView(generics.ListCreateAPIView):
    queryset = StudentMapping.objects.select_related(
        'student', 'course_offering__course_structure__course'
    ).all()
    serializer_class = StudentMappingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by student
        student_usn = self.request.query_params.get('student')
        if student_usn:
            queryset = queryset.filter(student__usn=student_usn)
        
        # Filter by course offering
        offering_id = self.request.query_params.get('offering')
        if offering_id:
            queryset = queryset.filter(course_offering_id=offering_id)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        return queryset

# Course Registration Views
class CourseRegistrationListCreateView(generics.ListCreateAPIView):
    queryset = CourseRegistration.objects.select_related(
        'student', 'course_offering__course_structure__course', 'approved_by'
    ).all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CourseRegistrationCreateSerializer
        return CourseRegistrationSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by student
        student_usn = self.request.query_params.get('student')
        if student_usn:
            queryset = queryset.filter(student__usn=student_usn)
        
        # Filter by status
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by course type
        course_type = self.request.query_params.get('course_type')
        if course_type:
            queryset = queryset.filter(course_type=course_type)
        
        return queryset

class CourseRegistrationRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseRegistration.objects.select_related(
        'student', 'course_offering__course_structure__course', 'approved_by'
    ).all()
    serializer_class = CourseRegistrationSerializer
    permission_classes = [permissions.IsAuthenticated]

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def course_stats(request):
    """Get course management statistics"""
    stats = {
        'total_courses': Course.objects.count(),
        'active_courses': Course.objects.filter(is_active=True).count(),
        'total_structures': CourseStructure.objects.count(),
        'active_structures': CourseStructure.objects.filter(is_active=True).count(),
        'total_offerings': CourseOffering.objects.count(),
        'active_offerings': CourseOffering.objects.filter(status='running').count(),
        'total_allocations': FacultyAllocation.objects.filter(is_active=True).count(),
        'total_registrations': CourseRegistration.objects.count(),
        
        # Courses by category
        'courses_by_category': dict(
            CourseStructure.objects.values('course_category__category').annotate(
                count=Count('id')
            ).values_list('course_category__category', 'count')
        ),
        
        # Courses by SEE mode
        'courses_by_see_mode': dict(
            CourseStructure.objects.values('see_mode__mode').annotate(
                count=Count('id')
            ).values_list('see_mode__mode', 'count')
        ),
        
        # Average course credit
        'avg_course_credit': Course.objects.aggregate(
            avg_credit=Avg('credit')
        )['avg_credit'] or 0,
        
        # Course offerings by status
        'offerings_by_status': dict(
            CourseOffering.objects.values('status').annotate(
                count=Count('id')
            ).values_list('status', 'count')
        ),
        
        # Elective vs core courses
        'elective_vs_core': {
            'elective': CourseStructure.objects.filter(is_elective=True).count(),
            'core': CourseStructure.objects.filter(is_elective=False).count()
        }
    }
    
    return Response(stats)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def faculty_workload(request):
    """Get faculty workload analysis"""
    faculty_id = request.query_params.get('faculty_id')
    
    if faculty_id:
        # Get workload for specific faculty
        from faculty.models import Faculty
        try:
            faculty = Faculty.objects.get(id=faculty_id)
            allocations = FacultyAllocation.objects.filter(
                faculty=faculty, is_active=True
            ).select_related('course_offering__course_structure__course')
            
            workload = {
                'faculty_id': faculty.id,
                'faculty_name': faculty.name,
                'total_courses': allocations.count(),
                'total_hours': allocations.aggregate(
                    total=Sum('lecture_hours') + Sum('tutorial_hours') + Sum('practical_hours')
                )['total'] or 0,
                'lecture_hours': allocations.aggregate(total=Sum('lecture_hours'))['total'] or 0,
                'tutorial_hours': allocations.aggregate(total=Sum('tutorial_hours'))['total'] or 0,
                'practical_hours': allocations.aggregate(total=Sum('practical_hours'))['total'] or 0,
                'allocations': FacultyAllocationSerializer(allocations, many=True).data
            }
            
            return Response(workload)
            
        except Faculty.DoesNotExist:
            return Response(
                {'error': 'Faculty not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    else:
        # Get workload summary for all faculty
        from django.db.models import F
        
        workloads = FacultyAllocation.objects.filter(
            is_active=True
        ).values(
            'faculty__id', 'faculty__name'
        ).annotate(
            total_courses=Count('id'),
            total_hours=Sum(F('lecture_hours') + F('tutorial_hours') + F('practical_hours')),
            lecture_hours=Sum('lecture_hours'),
            tutorial_hours=Sum('tutorial_hours'),
            practical_hours=Sum('practical_hours')
        ).order_by('-total_hours')
        
        return Response({
            'faculty_workloads': list(workloads)
        })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def approve_registration(request, registration_id):
    """Approve a course registration"""
    try:
        registration = CourseRegistration.objects.get(id=registration_id)
        
        if registration.status != 'registered':
            return Response(
                {'error': 'Registration is not in registered status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if there's capacity
        if registration.course_offering.is_full:
            return Response(
                {'error': 'Course offering is full'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        registration.status = 'approved'
        registration.approved_date = timezone.now()
        # You might want to set approved_by based on the requesting user
        registration.save()
        
        # Update course offering enrollment count
        offering = registration.course_offering
        offering.current_enrollment = offering.registrations.filter(
            status='approved'
        ).count()
        offering.save()
        
        return Response({
            'message': 'Registration approved successfully',
            'registration': CourseRegistrationSerializer(registration).data
        })
        
    except CourseRegistration.DoesNotExist:
        return Response(
            {'error': 'Registration not found'},
            status=status.HTTP_404_NOT_FOUND
        )
