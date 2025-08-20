from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from .models import TimetableSlot, ClassSchedule
from .serializers import (
    TimetableSlotSerializer, TimetableSlotListSerializer,
    ClassScheduleSerializer, ClassScheduleListSerializer,
    ClassScheduleCreateSerializer, TimetableViewSerializer,
    ScheduleStatsSerializer
)
from students.models import Section
from faculty.models import Faculty

class TimetableSlotListCreateView(generics.ListCreateAPIView):
    """List all timetable slots or create a new one"""
    queryset = TimetableSlot.objects.all()
    serializer_class = TimetableSlotSerializer
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return TimetableSlotListSerializer
        return TimetableSlotSerializer

    def get_queryset(self):
        queryset = TimetableSlot.objects.all()
        
        # Filter by day
        day = self.request.query_params.get('day')
        if day:
            queryset = queryset.filter(day_of_week=day)
        
        # Filter by slot type
        slot_type = self.request.query_params.get('slot_type')
        if slot_type:
            queryset = queryset.filter(slot_type=slot_type)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        return queryset.annotate(
            scheduled_classes_count=Count('scheduled_classes')
        )


class TimetableSlotDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a timetable slot"""
    queryset = TimetableSlot.objects.all()
    serializer_class = TimetableSlotSerializer


class ClassScheduleListCreateView(generics.ListCreateAPIView):
    """List all class schedules or create a new one"""
    queryset = ClassSchedule.objects.all()
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ClassScheduleCreateSerializer
        return ClassScheduleListSerializer

    def get_queryset(self):
        queryset = ClassSchedule.objects.select_related(
            'course_offering__course_structure__course',
            'course_offering__section',
            'timetable_slot',
            'faculty'
        ).all()
        
        # Filter by section
        section_id = self.request.query_params.get('section_id')
        if section_id:
            queryset = queryset.filter(course_offering__section_id=section_id)
        
        # Filter by faculty
        faculty_id = self.request.query_params.get('faculty_id')
        if faculty_id:
            queryset = queryset.filter(faculty_id=faculty_id)
        
        # Filter by course
        course_id = self.request.query_params.get('course_id')
        if course_id:
            queryset = queryset.filter(course_offering__course_structure__course_id=course_id)
        
        # Filter by day
        day = self.request.query_params.get('day')
        if day:
            queryset = queryset.filter(timetable_slot__day_of_week=day)
        
        # Filter by schedule type
        schedule_type = self.request.query_params.get('schedule_type')
        if schedule_type:
            queryset = queryset.filter(schedule_type=schedule_type)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        return queryset


class ClassScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a class schedule"""
    queryset = ClassSchedule.objects.all()
    serializer_class = ClassScheduleSerializer


@api_view(['GET'])
def section_timetable(request, section_id):
    """Get timetable for a specific section"""
    section = get_object_or_404(Section, id=section_id)
    
    schedules = ClassSchedule.objects.filter(
        course_offering__section=section,
        is_active=True
    ).select_related(
        'course_offering__course_structure__course',
        'timetable_slot',
        'faculty'
    )
    
    # Organize by days
    timetable = {
        'monday': [],
        'tuesday': [],
        'wednesday': [],
        'thursday': [],
        'friday': [],
        'saturday': [],
        'sunday': []
    }
    
    for schedule in schedules:
        day = schedule.timetable_slot.day_of_week
        serialized_schedule = ClassScheduleListSerializer(schedule).data
        timetable[day].append(serialized_schedule)
    
    # Sort by time for each day
    for day in timetable:
        timetable[day].sort(key=lambda x: x['timetable_slot_info'])
    
    return Response({
        'section_id': section.id,
        'section_name': section.name,
        'timetable': timetable
    })


@api_view(['GET'])
def faculty_timetable(request, faculty_id):
    """Get timetable for a specific faculty"""
    faculty = get_object_or_404(Faculty, id=faculty_id)
    
    schedules = ClassSchedule.objects.filter(
        faculty=faculty,
        is_active=True
    ).select_related(
        'course_offering__course_structure__course',
        'course_offering__section',
        'timetable_slot'
    )
    
    # Organize by days
    timetable = {
        'monday': [],
        'tuesday': [],
        'wednesday': [],
        'thursday': [],
        'friday': [],
        'saturday': [],
        'sunday': []
    }
    
    for schedule in schedules:
        day = schedule.timetable_slot.day_of_week
        serialized_schedule = ClassScheduleListSerializer(schedule).data
        timetable[day].append(serialized_schedule)
    
    # Sort by time for each day
    for day in timetable:
        timetable[day].sort(key=lambda x: x['timetable_slot_info'])
    
    return Response({
        'faculty_id': faculty.id,
        'faculty_name': faculty.name,
        'timetable': timetable
    })


@api_view(['GET'])
def schedule_stats(request):
    """Get schedule and timetable statistics"""
    # Basic counts
    total_slots = TimetableSlot.objects.count()
    active_slots = TimetableSlot.objects.filter(is_active=True).count()
    total_schedules = ClassSchedule.objects.count()
    active_schedules = ClassSchedule.objects.filter(is_active=True).count()
    
    # Schedules by type
    schedules_by_type = {}
    for choice in ClassSchedule.SCHEDULE_TYPE_CHOICES:
        count = ClassSchedule.objects.filter(
            schedule_type=choice[0], 
            is_active=True
        ).count()
        schedules_by_type[choice[1]] = count
    
    # Schedules by day
    schedules_by_day = {}
    for choice in TimetableSlot.DAY_CHOICES:
        count = ClassSchedule.objects.filter(
            timetable_slot__day_of_week=choice[0],
            is_active=True
        ).count()
        schedules_by_day[choice[1]] = count
    
    # Faculty schedule counts
    faculty_schedule_count = {}
    faculty_schedules = ClassSchedule.objects.filter(
        is_active=True
    ).values('faculty__name').annotate(
        schedule_count=Count('id')
    ).order_by('-schedule_count')
    
    for item in faculty_schedules:
        faculty_schedule_count[item['faculty__name']] = item['schedule_count']
    
    # Room utilization
    room_utilization = {}
    room_schedules = ClassSchedule.objects.filter(
        is_active=True,
        room_number__isnull=False
    ).exclude(room_number='').values('room_number', 'building').annotate(
        usage_count=Count('id')
    ).order_by('-usage_count')
    
    for item in room_schedules[:10]:  # Top 10 rooms
        room_key = f"Room {item['room_number']}"
        if item['building']:
            room_key += f", {item['building']}"
        room_utilization[room_key] = item['usage_count']
    
    stats = {
        'total_slots': total_slots,
        'active_slots': active_slots,
        'total_schedules': total_schedules,
        'active_schedules': active_schedules,
        'schedules_by_type': schedules_by_type,
        'schedules_by_day': schedules_by_day,
        'faculty_schedule_count': faculty_schedule_count,
        'room_utilization': room_utilization
    }
    
    return Response(stats)


@api_view(['GET'])
def slot_availability(request):
    """Check slot availability for scheduling"""
    day = request.query_params.get('day')
    section_id = request.query_params.get('section_id')
    faculty_id = request.query_params.get('faculty_id')
    
    if not day:
        return Response(
            {'error': 'Day parameter is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    slots = TimetableSlot.objects.filter(
        day_of_week=day,
        is_active=True
    ).order_by('start_time')
    
    available_slots = []
    
    for slot in slots:
        is_available = True
        conflicts = []
        
        # Check section conflict
        if section_id:
            section_conflict = ClassSchedule.objects.filter(
                timetable_slot=slot,
                course_offering__section_id=section_id,
                is_active=True
            ).exists()
            if section_conflict:
                is_available = False
                conflicts.append(f"Section {section_id} already scheduled")
        
        # Check faculty conflict
        if faculty_id:
            faculty_conflict = ClassSchedule.objects.filter(
                timetable_slot=slot,
                faculty_id=faculty_id,
                is_active=True
            ).exists()
            if faculty_conflict:
                is_available = False
                conflicts.append(f"Faculty {faculty_id} already scheduled")
        
        slot_data = TimetableSlotListSerializer(slot).data
        slot_data['is_available'] = is_available
        slot_data['conflicts'] = conflicts
        available_slots.append(slot_data)
    
    return Response({
        'day': day,
        'section_id': section_id,
        'faculty_id': faculty_id,
        'available_slots': available_slots
    })


@api_view(['POST'])
def bulk_schedule_create(request):
    """Create multiple class schedules at once"""
    schedules_data = request.data.get('schedules', [])
    
    if not schedules_data:
        return Response(
            {'error': 'No schedules data provided'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    created_schedules = []
    errors = []
    
    for i, schedule_data in enumerate(schedules_data):
        serializer = ClassScheduleCreateSerializer(data=schedule_data)
        
        if serializer.is_valid():
            try:
                schedule = serializer.save()
                created_schedules.append(
                    ClassScheduleListSerializer(schedule).data
                )
            except Exception as e:
                errors.append(f"Schedule {i+1}: {str(e)}")
        else:
            errors.append(f"Schedule {i+1}: {serializer.errors}")
    
    return Response({
        'created_schedules': created_schedules,
        'errors': errors,
        'total_created': len(created_schedules),
        'total_errors': len(errors)
    })
