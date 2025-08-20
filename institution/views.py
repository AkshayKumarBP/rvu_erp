from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count
from .models import School, Program, AdmissionBatch, SPBGroup
from .serializers import (
    SchoolSerializer, 
    ProgramSerializer, 
    AdmissionBatchSerializer,
    SPBGroupSerializer,
    SPBGroupDetailSerializer
)

# School Views
class SchoolListCreateView(generics.ListCreateAPIView):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_permissions(self):
        if self.request.method == 'POST':
            # Only admin can create schools
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

class SchoolRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            # Only admin can modify schools
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

# Program Views
class ProgramListCreateView(generics.ListCreateAPIView):
    queryset = Program.objects.all()
    serializer_class = ProgramSerializer
    permission_classes = [permissions.IsAuthenticated]

class ProgramRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Program.objects.all()
    serializer_class = ProgramSerializer
    permission_classes = [permissions.IsAuthenticated]

# Admission Batch Views
class AdmissionBatchListCreateView(generics.ListCreateAPIView):
    queryset = AdmissionBatch.objects.all()
    serializer_class = AdmissionBatchSerializer
    permission_classes = [permissions.IsAuthenticated]

class AdmissionBatchRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = AdmissionBatch.objects.all()
    serializer_class = AdmissionBatchSerializer
    permission_classes = [permissions.IsAuthenticated]

# SPB Group Views
class SPBGroupListCreateView(generics.ListCreateAPIView):
    queryset = SPBGroup.objects.select_related('school', 'program', 'adm_batch').all()
    serializer_class = SPBGroupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by query parameters
        school_id = self.request.query_params.get('school')
        program_id = self.request.query_params.get('program')
        batch_year = self.request.query_params.get('batch_year')
        
        if school_id:
            queryset = queryset.filter(school_id=school_id)
        if program_id:
            queryset = queryset.filter(program_id=program_id)
        if batch_year:
            queryset = queryset.filter(adm_batch__year=batch_year)
        
        return queryset

class SPBGroupRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SPBGroup.objects.select_related('school', 'program', 'adm_batch').all()
    serializer_class = SPBGroupDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def institution_stats(request):
    """Get institution statistics"""
    stats = {
        'schools_count': School.objects.count(),
        'programs_count': Program.objects.count(),
        'batches_count': AdmissionBatch.objects.count(),
        'spb_groups_count': SPBGroup.objects.count(),
        'recent_batches': AdmissionBatch.objects.order_by('-year')[:5].values('id', 'year'),
        'schools_with_groups': School.objects.annotate(
            groups_count=Count('spb_groups')
        ).values('id', 'name', 'nickname', 'groups_count')[:10]
    }
    return Response(stats)
