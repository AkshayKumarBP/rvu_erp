from collections import defaultdict
from datetime import date

from django.shortcuts import get_object_or_404
from django.db.models import Count
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import AttendanceSession, AttendanceRecord, StudentAttendanceSummary
from .serializers import (
    AttendanceSessionSerializer,
    AttendanceSessionListSerializer,
    AttendanceRecordSerializer,
    AttendanceRecordListSerializer,
    StudentAttendanceSummarySerializer,
    AttendanceStatsSerializer,
    BulkAttendanceSerializer,
    SessionStartSerializer,
    SessionCompleteSerializer,
)


class AttendanceSessionListCreateView(generics.ListCreateAPIView):
    """List or create attendance sessions"""
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return AttendanceSessionListSerializer
        return AttendanceSessionSerializer

    def get_queryset(self):
        queryset = AttendanceSession.objects.select_related(
            'class_schedule__course_offering__course_structure__course',
            'class_schedule__course_offering__section',
            'class_schedule__timetable_slot',
            'conducted_by',
        ).all()

        # Filters
        class_schedule_id = self.request.query_params.get('class_schedule')
        if class_schedule_id:
            queryset = queryset.filter(class_schedule_id=class_schedule_id)

        faculty_id = self.request.query_params.get('faculty')
        if faculty_id:
            queryset = queryset.filter(conducted_by_id=faculty_id)

        section_id = self.request.query_params.get('section')
        if section_id:
            queryset = queryset.filter(class_schedule__course_offering__section_id=section_id)

        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)

        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(session_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(session_date__lte=end_date)

        session_date = self.request.query_params.get('date')
        if session_date:
            queryset = queryset.filter(session_date=session_date)

        return queryset.order_by('-session_date', 'class_schedule__timetable_slot__start_time')


class AttendanceSessionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete an attendance session"""
    queryset = AttendanceSession.objects.select_related(
        'class_schedule__course_offering__course_structure__course',
        'class_schedule__course_offering__section',
        'class_schedule__timetable_slot',
        'conducted_by',
    ).all()
    serializer_class = AttendanceSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

class AttendanceRecordListCreateView(generics.ListCreateAPIView):
    """List or create attendance records"""
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return AttendanceRecordListSerializer
        return AttendanceRecordSerializer

    def get_queryset(self):
        queryset = AttendanceRecord.objects.select_related(
            'attendance_session__class_schedule__course_offering__course_structure__course',
            'attendance_session__class_schedule__course_offering__section',
            'student',
            'marked_by',
        ).all()

        session_id = self.request.query_params.get('attendance_session')
        if session_id:
            queryset = queryset.filter(attendance_session_id=session_id)

        student_usn = self.request.query_params.get('student')
        if student_usn:
            queryset = queryset.filter(student__usn=student_usn)

        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)

        return queryset.order_by('student__usn')


class AttendanceRecordDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a single attendance record"""
    queryset = AttendanceRecord.objects.select_related('student', 'attendance_session').all()
    serializer_class = AttendanceRecordSerializer
    permission_classes = [permissions.IsAuthenticated]


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def bulk_mark_attendance(request):
    """Create or update multiple attendance records in one request"""
    serializer = BulkAttendanceSerializer(data=request.data, context={'request': request})
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    result = serializer.save()
    return Response({
        'attendance_session': result['attendance_session'].id,
        'created_or_updated_records': AttendanceRecordListSerializer(result['created_records'], many=True).data,
        'errors': result['errors'],
    }, status=status.HTTP_200_OK)


@api_view(['POST', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def start_session(request, session_id: int):
    """Mark a session as ongoing and optionally set start/time and notes"""
    session = get_object_or_404(AttendanceSession, id=session_id)
    serializer = SessionStartSerializer(instance=session, data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    serializer.save()
    return Response(AttendanceSessionSerializer(session).data)


@api_view(['POST', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def complete_session(request, session_id: int):
    """Complete a session and update computed counts"""
    session = get_object_or_404(AttendanceSession, id=session_id)
    serializer = SessionCompleteSerializer(instance=session, data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    serializer.save()
    return Response(AttendanceSessionSerializer(session).data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def sessions_for_schedule(request, schedule_id: int):
    """List sessions for a given class schedule"""
    sessions = AttendanceSession.objects.filter(class_schedule_id=schedule_id).order_by('-session_date')
    return Response(AttendanceSessionListSerializer(sessions, many=True).data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def student_attendance_summary(request, student_usn: str):
    """Return or build attendance summaries for a student across all schedules"""
    # Ensure summaries exist/are updated based on current records
    # Find all schedules the student has attendance for and update summaries
    schedule_ids = AttendanceRecord.objects.filter(student__usn=student_usn).values_list(
        'attendance_session__class_schedule_id', flat=True
    ).distinct()

    # Resolve student id once
    first_record = AttendanceRecord.objects.filter(student__usn=student_usn).select_related('student').first()
    if first_record:
        student_id = first_record.student_id
        for schedule_id in schedule_ids:
            summary, _ = StudentAttendanceSummary.objects.get_or_create(
                student_id=student_id,
                class_schedule_id=schedule_id,
            )
            summary.update_summary()

    summaries = StudentAttendanceSummary.objects.filter(student__usn=student_usn)
    return Response(StudentAttendanceSummarySerializer(summaries, many=True).data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def attendance_stats(request):
    """Aggregate attendance statistics for dashboards"""
    total_sessions = AttendanceSession.objects.count()
    completed_sessions = AttendanceSession.objects.filter(status='completed').count()
    ongoing_sessions = AttendanceSession.objects.filter(status='ongoing').count()
    scheduled_sessions = AttendanceSession.objects.filter(status='scheduled').count()
    cancelled_sessions = AttendanceSession.objects.filter(status='cancelled').count()

    # Records by status
    total_records = AttendanceRecord.objects.count()
    status_counts = dict(
        AttendanceRecord.objects.values('status').annotate(count=Count('id')).values_list('status', 'count')
    )

    # Overall percentage (present+late over all records excluding excused/medical)
    denominator = AttendanceRecord.objects.exclude(status__in=['excused', 'medical']).count()
    attended = AttendanceRecord.objects.filter(status__in=['present', 'late']).count()
    overall_percentage = round((attended / denominator) * 100, 2) if denominator else 0

    # Sessions by date
    sessions_by_date = dict(
        AttendanceSession.objects.values_list('session_date').annotate(count=Count('id')).values_list('session_date', 'count')
    )
    sessions_by_date = {str(k): v for k, v in sessions_by_date.items()}

    # Attendance by course (avg session attendance percentage per class schedule)
    by_schedule = defaultdict(lambda: {'sessions': 0, 'attended': 0, 'total': 0, 'course': '', 'section': ''})
    sessions = AttendanceSession.objects.select_related(
        'class_schedule__course_offering__course_structure__course',
        'class_schedule__course_offering__section'
    )
    for s in sessions:
        key = s.class_schedule_id
        info = by_schedule[key]
        info['sessions'] += 1
        info['attended'] += s.present_count + s.late_count
        info['total'] += s.total_students
        info['course'] = s.class_schedule.course_code
        info['section'] = s.class_schedule.section_name

    attendance_by_course = []
    for _, val in by_schedule.items():
        avg_pct = round((val['attended'] / val['total']) * 100, 2) if val['total'] else 0
        attendance_by_course.append({
            'course': val['course'],
            'section': val['section'],
            'sessions': val['sessions'],
            'avg_attendance_percentage': avg_pct,
        })

    shortage_students = StudentAttendanceSummary.objects.filter(attendance_percentage__lt=75).count()

    payload = {
        'total_sessions': total_sessions,
        'completed_sessions': completed_sessions,
        'ongoing_sessions': ongoing_sessions,
        'scheduled_sessions': scheduled_sessions,
        'cancelled_sessions': cancelled_sessions,
        'total_records': total_records,
        'overall_attendance_percentage': overall_percentage,
        'attendance_by_status': status_counts,
        'attendance_by_course': attendance_by_course,
        'shortage_students': shortage_students,
        'sessions_by_date': sessions_by_date,
    }

    serializer = AttendanceStatsSerializer(payload)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_today_session_for_schedule(request, schedule_id: int):
    """Convenience endpoint: create today's session for a class schedule if not exists"""
    session, created = AttendanceSession.objects.get_or_create(
        class_schedule_id=schedule_id,
        session_date=date.today(),
        defaults={'conducted_by_id': request.data.get('conducted_by')}
    )
    return Response({
        'created': created,
        'session': AttendanceSessionSerializer(session).data,
    })

