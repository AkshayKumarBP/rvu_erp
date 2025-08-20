from rest_framework import serializers
from .models import TimetableSlot, ClassSchedule
from courses.models import CourseOffering
from faculty.models import Faculty

class TimetableSlotSerializer(serializers.ModelSerializer):
    """Serializer for timetable slots"""
    day_display = serializers.CharField(source='get_day_of_week_display', read_only=True)
    slot_type_display = serializers.CharField(source='get_slot_type_display', read_only=True)
    
    class Meta:
        model = TimetableSlot
        fields = [
            'id', 'slot_name', 'day_of_week', 'day_display', 'start_time', 
            'end_time', 'slot_type', 'slot_type_display', 'duration_minutes', 
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):
        """Validate timetable slot data"""
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        
        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError("Start time must be before end time")
        
        return data

    def create(self, validated_data):
        """Create timetable slot with automatic duration calculation"""
        if 'duration_minutes' not in validated_data:
            start_time = validated_data['start_time']
            end_time = validated_data['end_time']
            start_minutes = start_time.hour * 60 + start_time.minute
            end_minutes = end_time.hour * 60 + end_time.minute
            validated_data['duration_minutes'] = end_minutes - start_minutes
        
        return super().create(validated_data)


class TimetableSlotListSerializer(serializers.ModelSerializer):
    """Simplified serializer for timetable slot lists"""
    day_display = serializers.CharField(source='get_day_of_week_display', read_only=True)
    slot_type_display = serializers.CharField(source='get_slot_type_display', read_only=True)
    scheduled_classes_count = serializers.IntegerField(
        source='scheduled_classes.count', 
        read_only=True
    )
    
    class Meta:
        model = TimetableSlot
        fields = [
            'id', 'slot_name', 'day_of_week', 'day_display', 'start_time', 
            'end_time', 'slot_type', 'slot_type_display', 'duration_minutes',
            'is_active', 'scheduled_classes_count'
        ]


class ClassScheduleSerializer(serializers.ModelSerializer):
    """Serializer for class schedules"""
    course_code = serializers.CharField(source='course_code', read_only=True)
    course_name = serializers.CharField(
        source='course_offering.course_structure.course.course_name', 
        read_only=True
    )
    section_name = serializers.CharField(source='section_name', read_only=True)
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)
    faculty_email = serializers.CharField(source='faculty.email', read_only=True)
    timetable_slot_info = serializers.CharField(source='timetable_slot', read_only=True)
    schedule_type_display = serializers.CharField(source='get_schedule_type_display', read_only=True)
    full_location = serializers.CharField(read_only=True)
    
    class Meta:
        model = ClassSchedule
        fields = [
            'id', 'course_offering', 'timetable_slot', 'faculty',
            'room_number', 'building', 'full_location', 'schedule_type',
            'schedule_type_display', 'topic', 'is_active', 'specific_date',
            'notes', 'course_code', 'course_name', 'section_name',
            'faculty_name', 'faculty_email', 'timetable_slot_info',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ClassScheduleListSerializer(serializers.ModelSerializer):
    """Simplified serializer for class schedule lists"""
    course_code = serializers.CharField(source='course_code', read_only=True)
    course_name = serializers.CharField(
        source='course_offering.course_structure.course.course_name', 
        read_only=True
    )
    section_name = serializers.CharField(source='section_name', read_only=True)
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)
    timetable_slot_info = serializers.CharField(source='timetable_slot', read_only=True)
    schedule_type_display = serializers.CharField(source='get_schedule_type_display', read_only=True)
    full_location = serializers.CharField(read_only=True)
    
    class Meta:
        model = ClassSchedule
        fields = [
            'id', 'course_code', 'course_name', 'section_name',
            'faculty_name', 'timetable_slot_info', 'full_location',
            'schedule_type', 'schedule_type_display', 'topic', 'is_active'
        ]


class ClassScheduleCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating class schedules with validation"""
    
    class Meta:
        model = ClassSchedule
        fields = [
            'course_offering', 'timetable_slot', 'faculty',
            'room_number', 'building', 'schedule_type', 'topic',
            'specific_date', 'notes'
        ]

    def validate(self, data):
        """Validate class schedule data"""
        course_offering = data.get('course_offering')
        timetable_slot = data.get('timetable_slot')
        faculty = data.get('faculty')
        
        # Check if faculty is allocated to this course offering
        if course_offering and faculty:
            if not course_offering.faculty_allocations.filter(
                faculty=faculty, 
                is_active=True
            ).exists():
                raise serializers.ValidationError(
                    f"Faculty {faculty.name} is not allocated to this course offering"
                )
        
        # Check for time slot conflicts (handled in model's clean method as well)
        if timetable_slot and course_offering:
            # Check section conflict
            existing_section_schedule = ClassSchedule.objects.filter(
                timetable_slot=timetable_slot,
                course_offering__section=course_offering.section,
                is_active=True
            )
            
            if self.instance:
                existing_section_schedule = existing_section_schedule.exclude(pk=self.instance.pk)
            
            if existing_section_schedule.exists():
                raise serializers.ValidationError(
                    f"Time slot {timetable_slot} is already occupied for section {course_offering.section.name}"
                )
            
            # Check faculty conflict
            existing_faculty_schedule = ClassSchedule.objects.filter(
                timetable_slot=timetable_slot,
                faculty=faculty,
                is_active=True
            )
            
            if self.instance:
                existing_faculty_schedule = existing_faculty_schedule.exclude(pk=self.instance.pk)
            
            if existing_faculty_schedule.exists():
                raise serializers.ValidationError(
                    f"Faculty {faculty.name} is already scheduled for time slot {timetable_slot}"
                )
        
        return data


class TimetableViewSerializer(serializers.Serializer):
    """Serializer for timetable view (section-wise or faculty-wise)"""
    monday = serializers.ListField(child=ClassScheduleListSerializer(), read_only=True)
    tuesday = serializers.ListField(child=ClassScheduleListSerializer(), read_only=True)
    wednesday = serializers.ListField(child=ClassScheduleListSerializer(), read_only=True)
    thursday = serializers.ListField(child=ClassScheduleListSerializer(), read_only=True)
    friday = serializers.ListField(child=ClassScheduleListSerializer(), read_only=True)
    saturday = serializers.ListField(child=ClassScheduleListSerializer(), read_only=True)
    sunday = serializers.ListField(child=ClassScheduleListSerializer(), read_only=True)


class ScheduleStatsSerializer(serializers.Serializer):
    """Serializer for schedule statistics"""
    total_slots = serializers.IntegerField()
    active_slots = serializers.IntegerField()
    total_schedules = serializers.IntegerField()
    active_schedules = serializers.IntegerField()
    schedules_by_type = serializers.DictField()
    schedules_by_day = serializers.DictField()
    faculty_schedule_count = serializers.DictField()
    room_utilization = serializers.DictField()
