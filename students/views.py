from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count, Q, Avg
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import StdProfileGroup, Section, Student, SectionHistory, StudentSemesterMap
from .serializers import (
    StdProfileGroupSerializer,
    SectionSerializer,
    StudentSerializer,
    StudentDetailSerializer,
    StudentCreateSerializer,
    SectionHistorySerializer,
    StudentSemesterMapSerializer,
    StudentSemesterMapDetailSerializer,
    StudentProgressSerializer
)

# Student Profile Group Views
class StdProfileGroupListCreateView(generics.ListCreateAPIView):
    queryset = StdProfileGroup.objects.all()
    serializer_class = StdProfileGroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by gender
        gender = self.request.query_params.get('gender')
        if gender:
            queryset = queryset.filter(gender=gender)
        
        # Filter by join year
        join_year = self.request.query_params.get('join_year')
        if join_year:
            queryset = queryset.filter(join_year=join_year)
        
        return queryset

class StdProfileGroupRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = StdProfileGroup.objects.all()
    serializer_class = StdProfileGroupSerializer
    permission_classes = [permissions.IsAuthenticated]

# Section Views
class SectionListCreateView(generics.ListCreateAPIView):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    permission_classes = [permissions.IsAuthenticated]

class SectionRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    permission_classes = [permissions.IsAuthenticated]

# Student Views
class StudentListCreateView(generics.ListCreateAPIView):
    queryset = Student.objects.select_related(
        'spb_group__school', 'spb_group__program', 'spb_group__adm_batch',
        'current_spb_group_semester__semester__academic_year',
        'current_section', 'std_profile_group'
    ).all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return StudentCreateSerializer
        return StudentSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        # Filter by SPB group
        spb_group_id = self.request.query_params.get('spb_group')
        if spb_group_id:
            queryset = queryset.filter(spb_group_id=spb_group_id)
        
        # Filter by school
        school_id = self.request.query_params.get('school')
        if school_id:
            queryset = queryset.filter(spb_group__school_id=school_id)
        
        # Filter by program
        program_id = self.request.query_params.get('program')
        if program_id:
            queryset = queryset.filter(spb_group__program_id=program_id)
        
        # Filter by batch year
        batch_year = self.request.query_params.get('batch_year')
        if batch_year:
            queryset = queryset.filter(spb_group__adm_batch__year=batch_year)
        
        # Filter by current section
        section_id = self.request.query_params.get('section')
        if section_id:
            queryset = queryset.filter(current_section_id=section_id)
        
        # Filter by gender
        gender = self.request.query_params.get('gender')
        if gender:
            queryset = queryset.filter(std_profile_group__gender=gender)
        
        # Search by name or USN
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(usn__icontains=search) | Q(email__icontains=search)
            )
        
        return queryset

class StudentRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Student.objects.select_related(
        'spb_group__school', 'spb_group__program', 'spb_group__adm_batch',
        'current_spb_group_semester__semester__academic_year',
        'current_section', 'std_profile_group'
    ).all()
    serializer_class = StudentDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'usn'

# Section History Views
class SectionHistoryListCreateView(generics.ListCreateAPIView):
    queryset = SectionHistory.objects.select_related(
        'student', 'section', 'spb_group_semester__semester__academic_year'
    ).all()
    serializer_class = SectionHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by student
        student_usn = self.request.query_params.get('student')
        if student_usn:
            queryset = queryset.filter(student__usn=student_usn)
        
        # Filter by section
        section_id = self.request.query_params.get('section')
        if section_id:
            queryset = queryset.filter(section_id=section_id)
        
        # Filter by semester
        semester_id = self.request.query_params.get('semester')
        if semester_id:
            queryset = queryset.filter(spb_group_semester__semester_id=semester_id)
        
        return queryset

class SectionHistoryRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SectionHistory.objects.select_related(
        'student', 'section', 'spb_group_semester__semester__academic_year'
    ).all()
    serializer_class = SectionHistorySerializer
    permission_classes = [permissions.IsAuthenticated]

# Student Semester Map Views
class StudentSemesterMapListCreateView(generics.ListCreateAPIView):
    queryset = StudentSemesterMap.objects.select_related(
        'student', 'spb_group_semester__semester__academic_year',
        'spb_group_semester__spb_group__school',
        'spb_group_semester__spb_group__program'
    ).all()
    serializer_class = StudentSemesterMapSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by student
        student_usn = self.request.query_params.get('student')
        if student_usn:
            queryset = queryset.filter(student__usn=student_usn)
        
        # Filter by semester
        semester_id = self.request.query_params.get('semester')
        if semester_id:
            queryset = queryset.filter(spb_group_semester__semester_id=semester_id)
        
        # Filter by status
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by academic year
        academic_year_id = self.request.query_params.get('academic_year')
        if academic_year_id:
            queryset = queryset.filter(spb_group_semester__semester__academic_year_id=academic_year_id)
        
        return queryset

class StudentSemesterMapRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = StudentSemesterMap.objects.select_related(
        'student', 'spb_group_semester__semester__academic_year',
        'spb_group_semester__spb_group__school',
        'spb_group_semester__spb_group__program'
    ).all()
    serializer_class = StudentSemesterMapDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

# Student Progress View
class StudentProgressView(generics.RetrieveAPIView):
    queryset = Student.objects.all()
    serializer_class = StudentProgressSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'usn'

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def student_stats(request):
    """Get student management statistics"""
    stats = {
        'total_students': Student.objects.count(),
        'active_students': Student.objects.filter(is_active=True).count(),
        'inactive_students': Student.objects.filter(is_active=False).count(),
        'total_sections': Section.objects.count(),
        'profile_groups_count': StdProfileGroup.objects.count(),
        
        # Students by gender
        'students_by_gender': dict(
            StdProfileGroup.objects.values('gender').annotate(
                count=Count('students')
            ).values_list('gender', 'count')
        ),
        
        # Students by batch year
        'students_by_batch': list(
            Student.objects.values('spb_group__adm_batch__year').annotate(
                count=Count('usn')
            ).values('spb_group__adm_batch__year', 'count').order_by('-spb_group__adm_batch__year')[:5]
        ),
        
        # Students by school
        'students_by_school': list(
            Student.objects.values('spb_group__school__name', 'spb_group__school__nickname').annotate(
                count=Count('usn')
            ).values('spb_group__school__name', 'spb_group__school__nickname', 'count')[:10]
        ),
        
        # Section utilization
        'section_utilization': list(
            Section.objects.annotate(
                current_students=Count('students', filter=Q(students__is_active=True))
            ).values('name', 'capacity', 'current_students')[:10]
        ),
        
        # Average CGPA
        'average_cgpa': StudentSemesterMap.objects.filter(
            cgpa__isnull=False
        ).aggregate(avg_cgpa=Avg('cgpa'))['avg_cgpa']
    }
    
    return Response(stats)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def promote_student(request, usn):
    """Promote student to next semester"""
    try:
        student = Student.objects.get(usn=usn)
        
        # Get next semester logic here
        current_semester_map = student.semester_maps.filter(
            spb_group_semester=student.current_spb_group_semester
        ).first()
        
        if current_semester_map:
            current_semester_map.status = 'promoted'
            current_semester_map.is_promoted = True
            current_semester_map.save()
            
            return Response({
                'message': f'Student {student.usn} promoted successfully',
                'student': StudentSerializer(student).data
            })
        else:
            return Response(
                {'error': 'Current semester mapping not found'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    except Student.DoesNotExist:
        return Response(
            {'error': 'Student not found'},
            status=status.HTTP_404_NOT_FOUND
        )

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_student_section(request, usn):
    """Change student's section"""
    try:
        student = Student.objects.get(usn=usn)
        new_section_id = request.data.get('section_id')
        reason = request.data.get('reason', '')
        
        if not new_section_id:
            return Response(
                {'error': 'section_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        new_section = Section.objects.get(id=new_section_id)
        
        # Create section history record
        if student.current_spb_group_semester:
            SectionHistory.objects.create(
                student=student,
                section=new_section,
                spb_group_semester=student.current_spb_group_semester,
                updated_on=timezone.now().date(),
                reason=reason
            )
        
        # Update student's current section
        old_section = student.current_section
        student.current_section = new_section
        student.save()
        
        return Response({
            'message': f'Student section changed from {old_section} to {new_section}',
            'student': StudentSerializer(student).data
        })
    
    except Student.DoesNotExist:
        return Response(
            {'error': 'Student not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Section.DoesNotExist:
        return Response(
            {'error': 'Section not found'},
            status=status.HTTP_404_NOT_FOUND
        )
