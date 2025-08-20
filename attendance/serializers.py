from rest_framework import serializers
from .models import AttendanceSession, AttendanceRecord, StudentAttendanceSummary
from scheduling.models import ClassSchedule
from students.models import Student
from faculty.models import Faculty

class AttendanceSessionSerializer(serializers.ModelSerializer):
    """Serializer for attendance sessions"""
    course_code = serializers.CharField(source='course_code', read_only=True)
    section_name = serializers.CharField(source='section_name', read_only=True)
    conducted_by_name = serializers.CharField(source='conducted_by.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    attendance_percentage = serializers.FloatField(read_only=True)
    duration_minutes = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = AttendanceSession
        fields = [
            'id', 'class_schedule', 'session_date', 'conducted_by',
            'conducted_by_name', 'status', 'status_display',
            'actual_start_time', 'actual_end_time', 'topic_covered',
            'session_notes', 'total_students', 'present_count',
            'absent_count', 'late_count', 'attendance_percentage',
            'duration_minutes', 'course_code', 'section_name',
            'created_at', 'updated_at', 'completed_at'
        ]
        read_only_fields = [
            'id', 'total_students', 'present_count', 'absent_count',
            'late_count', 'created_at', 'updated_at', 'completed_at'
        ]

    def validate(self, data):
        """Validate attendance session data"""
        actual_start_time = data.get('actual_start_time')
        actual_end_time = data.get('actual_end_time')
        
        if actual_start_time and actual_end_time:
            if actual_start_time >= actual_end_time:
                raise serializers.ValidationError("Start time must be before end time")
        
        return data


class AttendanceSessionListSerializer(serializers.ModelSerializer):
    """Simplified serializer for attendance session lists"""
    course_code = serializers.CharField(source='course_code', read_only=True)
    section_name = serializers.CharField(source='section_name', read_only=True)
    conducted_by_name = serializers.CharField(source='conducted_by.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    attendance_percentage = serializers.FloatField(read_only=True)
    
    class Meta:
        model = AttendanceSession
        fields = [
            'id', 'session_date', 'course_code', 'section_name',
            'conducted_by_name', 'status', 'status_display',
            'topic_covered', 'total_students', 'present_count',
            'absent_count', 'late_count', 'attendance_percentage'
        ]


class AttendanceRecordSerializer(serializers.ModelSerializer):
    """Serializer for attendance records"""
    student_name = serializers.CharField(source='student_name', read_only=True)
    student_usn = serializers.CharField(source='student_usn', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_present = serializers.BooleanField(read_only=True)
    session_info = serializers.CharField(source='session_info', read_only=True)
    marked_by_name = serializers.CharField(source='marked_by.name', read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'attendance_session', 'student', 'student_name',
            'student_usn', 'status', 'status_display', 'is_present',
            'marked_at', 'arrival_time', 'remarks', 'marked_by',
            'marked_by_name', 'session_info', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'marked_at', 'created_at', 'updated_at']

    def validate(self, data):
        """Validate attendance record"""
        attendance_session = data.get('attendance_session')
        student = data.get('student')
        
        if attendance_session and student:
            # Check if student is enrolled in the course
            course_offering = attendance_session.class_schedule.course_offering
            if not course_offering.student_mappings.filter(
                student=student, 
                is_active=True
            ).exists():
                raise serializers.ValidationError(
                    f"Student {student.usn} is not enrolled in this course"
                )
        
        return data


class AttendanceRecordListSerializer(serializers.ModelSerializer):
    """Simplified serializer for attendance record lists"""
    student_name = serializers.CharField(source='student_name', read_only=True)
    student_usn = serializers.CharField(source='student_usn', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_present = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'student_usn', 'student_name', 'status',
            'status_display', 'is_present', 'arrival_time', 'remarks'
        ]


class StudentAttendanceSummarySerializer(serializers.ModelSerializer):
    """Serializer for student attendance summary"""
    student_usn = serializers.CharField(source='student.usn', read_only=True)
    student_name = serializers.CharField(source='student.name', read_only=True)
    course_code = serializers.CharField(
        source='class_schedule.course_code', 
        read_only=True
    )
    course_name = serializers.CharField(
        source='class_schedule.course_offering.course_structure.course.course_name',
        read_only=True
    )
    section_name = serializers.CharField(
        source='class_schedule.section_name',
        read_only=True
    )
    is_shortage = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = StudentAttendanceSummary
        fields = [
            'id', 'student', 'student_usn', 'student_name',
            'class_schedule', 'course_code', 'course_name', 'section_name',
            'total_classes', 'present_classes', 'absent_classes',
            'late_classes', 'excused_classes', 'attendance_percentage',
            'is_shortage', 'last_updated', 'created_at'
        ]
        read_only_fields = [
            'id', 'total_classes', 'present_classes', 'absent_classes',
            'late_classes', 'excused_classes', 'attendance_percentage',
            'last_updated', 'created_at'
        ]


class AttendanceStatsSerializer(serializers.Serializer):
    """Serializer for attendance statistics"""
    total_sessions = serializers.IntegerField()
    completed_sessions = serializers.IntegerField()
    ongoing_sessions = serializers.IntegerField()
    scheduled_sessions = serializers.IntegerField()
    cancelled_sessions = serializers.IntegerField()
    total_records = serializers.IntegerField()
    overall_attendance_percentage = serializers.FloatField()
    attendance_by_status = serializers.DictField()
    attendance_by_course = serializers.ListField()
    shortage_students = serializers.IntegerField()
    sessions_by_date = serializers.DictField()


class BulkAttendanceSerializer(serializers.Serializer):
    """Serializer for bulk attendance marking"""
    attendance_session = serializers.PrimaryKeyRelatedField(
        queryset=AttendanceSession.objects.all()
    )
    records = serializers.ListField(
        child=serializers.DictField(
            child=serializers.CharField()
        )
    )
    
    def validate_records(self, value):
        """Validate attendance records format"""
        for record in value:
            if 'student_usn' not in record or 'status' not in record:
                raise serializers.ValidationError(
                    "Each record must contain 'student_usn' and 'status'"
                )
            
            if record['status'] not in ['present', 'absent', 'late', 'excused', 'medical']:
                raise serializers.ValidationError(
                    f"Invalid status: {record['status']}"
                )
        
        return value

    def create(self, validated_data):
        """Create bulk attendance records"""
        attendance_session = validated_data['attendance_session']
        records_data = validated_data['records']
        
        created_records = []
        errors = []
        
        for record_data in records_data:
            try:
                student = Student.objects.get(usn=record_data['student_usn'])
                
                # Check if record already exists
                attendance_record, created = AttendanceRecord.objects.update_or_create(
                    attendance_session=attendance_session,
                    student=student,
                    defaults={
                        'status': record_data['status'],
                        'arrival_time': record_data.get('arrival_time'),
                        'remarks': record_data.get('remarks', ''),
                        'marked_by': self.context.get('request').user.faculty if hasattr(self.context.get('request').user, 'faculty') else None
                    }
                )
                created_records.append(attendance_record)
                
            except Student.DoesNotExist:
                errors.append(f"Student with USN {record_data['student_usn']} not found")
            except Exception as e:
                errors.append(f"Error for USN {record_data['student_usn']}: {str(e)}")
        
        # Update attendance session counts
        attendance_session.update_attendance_counts()
        
        return {
            'attendance_session': attendance_session,
            'created_records': created_records,
            'errors': errors
        }


class SessionStartSerializer(serializers.Serializer):
    """Serializer for starting an attendance session"""
    actual_start_time = serializers.TimeField(required=False)
    topic_covered = serializers.CharField(max_length=200, required=False)
    session_notes = serializers.CharField(required=False)

    def update(self, instance, validated_data):
        """Update session to ongoing status"""
        instance.status = 'ongoing'
        instance.actual_start_time = validated_data.get(
            'actual_start_time', 
            instance.actual_start_time
        )
        instance.topic_covered = validated_data.get(
            'topic_covered', 
            instance.topic_covered
        )
        instance.session_notes = validated_data.get(
            'session_notes', 
            instance.session_notes
        )
        instance.save()
        return instance


class SessionCompleteSerializer(serializers.Serializer):
    """Serializer for completing an attendance session"""
    actual_end_time = serializers.TimeField(required=False)
    session_notes = serializers.CharField(required=False)

    def update(self, instance, validated_data):
        """Complete the session"""
        instance.actual_end_time = validated_data.get(
            'actual_end_time', 
            instance.actual_end_time
        )
        instance.session_notes = validated_data.get(
            'session_notes', 
            instance.session_notes
        )
        instance.complete_session()  # This will update status and counts
        return instance
