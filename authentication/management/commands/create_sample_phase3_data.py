from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
from courses.models import (
    Course, SEEMode, CourseCategory, CourseStructure,
    CourseOffering, FacultyAllocation
)
from students.models import StudentMapping, CourseRegistration, Student, Section
from faculty.models import Faculty
from academic.models import SPBGroupSemester
from institution.models import SPBGroup

class Command(BaseCommand):
    help = 'Create sample course and curriculum data for Phase 3'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating Phase 3 sample data...'))
        
        # Create basic course data
        self.create_see_modes()
        self.create_course_categories()
        self.create_sample_courses()
        
        # Create course structures and offerings
        self.create_course_structures()
        self.create_course_offerings()
        
        # Create faculty allocations
        self.create_faculty_allocations()
        
        # Create student mappings and registrations
        self.create_student_mappings()
        self.create_course_registrations()
        
        self.stdout.write(self.style.SUCCESS('Phase 3 sample data created successfully!'))

    def create_see_modes(self):
        see_modes = [
            {'mode': 'Theory', 'description': 'Written theoretical examination'},
            {'mode': 'Practical', 'description': 'Practical/Lab examination'},
            {'mode': 'Jury', 'description': 'Jury evaluation for presentations/projects'},
            {'mode': 'Viva', 'description': 'Oral examination'},
            {'mode': 'Project', 'description': 'Project-based evaluation'},
        ]
        
        for mode_data in see_modes:
            see_mode, created = SEEMode.objects.get_or_create(
                mode=mode_data['mode'],
                defaults=mode_data
            )
            if created:
                self.stdout.write(f'Created SEE mode: {see_mode.mode}')

    def create_course_categories(self):
        categories = [
            {'category': 'Major Core', 'desc': 'Core subjects of the major discipline'},
            {'category': 'Minor', 'desc': 'Minor subject offerings'},
            {'category': 'VAC', 'desc': 'Value Added Courses'},
            {'category': 'AEC', 'desc': 'Ability Enhancement Courses'},
            {'category': 'SEC', 'desc': 'Skill Enhancement Courses'},
            {'category': 'Open Elective', 'desc': 'Open elective courses'},
        ]
        
        for cat_data in categories:
            category, created = CourseCategory.objects.get_or_create(
                category=cat_data['category'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'Created course category: {category.category}')

    def create_sample_courses(self):
        courses = [
            {
                'course_code': 'CS101',
                'course_name': 'Programming Fundamentals',
                'credit': 4,
                'L': 3,
                'T': 1,
                'P': 0,
                'CIE': 50,
                'SEE': 50,
                'description': 'Introduction to programming concepts using Python',
                'prerequisites': 'Basic computer literacy',
                'learning_outcomes': 'Students will learn basic programming concepts',
            },
            {
                'course_code': 'CS102',
                'course_name': 'Data Structures',
                'credit': 4,
                'L': 3,
                'T': 0,
                'P': 1,
                'CIE': 50,
                'SEE': 50,
                'description': 'Fundamental data structures and algorithms',
                'prerequisites': 'CS101 - Programming Fundamentals',
            },
            {
                'course_code': 'CS103',
                'course_name': 'Database Management Systems',
                'credit': 3,
                'L': 2,
                'T': 1,
                'P': 0,
                'CIE': 50,
                'SEE': 50,
                'description': 'Introduction to database concepts and SQL',
            },
            {
                'course_code': 'CS104',
                'course_name': 'Web Development Lab',
                'credit': 2,
                'L': 0,
                'T': 0,
                'P': 2,
                'CIE': 60,
                'SEE': 40,
                'description': 'Hands-on web development using modern frameworks',
            },
            {
                'course_code': 'MA101',
                'course_name': 'Engineering Mathematics I',
                'credit': 4,
                'L': 3,
                'T': 1,
                'P': 0,
                'CIE': 50,
                'SEE': 50,
                'description': 'Calculus and differential equations for engineers',
            },
            {
                'course_code': 'PH101',
                'course_name': 'Engineering Physics',
                'credit': 3,
                'L': 3,
                'T': 0,
                'P': 0,
                'CIE': 50,
                'SEE': 50,
                'description': 'Physics fundamentals for engineering students',
            },
        ]
        
        for course_data in courses:
            course, created = Course.objects.get_or_create(
                course_code=course_data['course_code'],
                defaults=course_data
            )
            if created:
                self.stdout.write(f'Created course: {course.course_code} - {course.course_name}')

    def create_course_structures(self):
        try:
            # Get required objects
            spb_group_semester = SPBGroupSemester.objects.first()
            if not spb_group_semester:
                self.stdout.write('No SPB group semester found. Run previous data setup commands first.')
                return
            
            theory_mode = SEEMode.objects.get(mode='Theory')
            practical_mode = SEEMode.objects.get(mode='Practical')
            major_core = CourseCategory.objects.get(category='Major Core')
            aec = CourseCategory.objects.get(category='AEC')
            
            # Create course structures
            structures = [
                {
                    'course_code': 'CS101',
                    'category': major_core,
                    'see_mode': theory_mode,
                    'is_elective': False,
                },
                {
                    'course_code': 'CS102',
                    'category': major_core,
                    'see_mode': theory_mode,
                    'is_elective': False,
                },
                {
                    'course_code': 'CS103',
                    'category': major_core,
                    'see_mode': theory_mode,
                    'is_elective': True,
                },
                {
                    'course_code': 'CS104',
                    'category': major_core,
                    'see_mode': practical_mode,
                    'is_elective': False,
                },
                {
                    'course_code': 'MA101',
                    'category': aec,
                    'see_mode': theory_mode,
                    'is_elective': False,
                },
                {
                    'course_code': 'PH101',
                    'category': aec,
                    'see_mode': theory_mode,
                    'is_elective': False,
                },
            ]
            
            for struct_data in structures:
                course = Course.objects.get(course_code=struct_data['course_code'])
                structure, created = CourseStructure.objects.get_or_create(
                    spb_group_semester=spb_group_semester,
                    course=course,
                    defaults={
                        'course_category': struct_data['category'],
                        'see_mode': struct_data['see_mode'],
                        'is_elective': struct_data['is_elective'],
                        'min_students': 5,
                        'max_students': 60,
                    }
                )
                if created:
                    self.stdout.write(f'Created course structure: {course.course_code} for {spb_group_semester}')
                    
        except Exception as e:
            self.stdout.write(f'Error creating course structures: {e}')

    def create_course_offerings(self):
        try:
            structures = CourseStructure.objects.all()
            sections = Section.objects.all()[:2]  # Get first 2 sections
            
            for structure in structures:
                for section in sections:
                    offering, created = CourseOffering.objects.get_or_create(
                        course_structure=structure,
                        section=section,
                        defaults={
                            'max_capacity': 30,
                            'current_enrollment': 0,
                            'status': 'planning',
                            'registration_start': timezone.now(),
                            'registration_end': timezone.now() + timedelta(days=30),
                        }
                    )
                    if created:
                        self.stdout.write(f'Created course offering: {structure.course.course_code} - Section {section.name}')
                        
        except Exception as e:
            self.stdout.write(f'Error creating course offerings: {e}')

    def create_faculty_allocations(self):
        try:
            offerings = CourseOffering.objects.all()[:4]  # Get first 4 offerings
            faculty_members = Faculty.objects.all()[:3]  # Get first 3 faculty
            
            if not faculty_members:
                self.stdout.write('No faculty found. Run phase 2 data setup first.')
                return
            
            roles = ['instructor', 'co_instructor', 'lab_instructor']
            
            for i, offering in enumerate(offerings):
                faculty = faculty_members[i % len(faculty_members)]
                role = roles[i % len(roles)]
                
                allocation, created = FacultyAllocation.objects.get_or_create(
                    course_offering=offering,
                    faculty=faculty,
                    role=role,
                    defaults={
                        'lecture_hours': 3.0 if role == 'instructor' else 1.0,
                        'tutorial_hours': 1.0 if role == 'instructor' else 0.0,
                        'practical_hours': 2.0 if role == 'lab_instructor' else 0.0,
                        'is_active': True,
                        'start_date': date.today(),
                    }
                )
                if created:
                    self.stdout.write(f'Created faculty allocation: {faculty.name} - {offering} ({role})')
                    
        except Exception as e:
            self.stdout.write(f'Error creating faculty allocations: {e}')

    def create_student_mappings(self):
        try:
            students = Student.objects.all()[:4]  # Get first 4 students
            offerings = CourseOffering.objects.all()[:3]  # Get first 3 offerings
            
            if not students:
                self.stdout.write('No students found. Run phase 2 data setup first.')
                return
            
            for student in students:
                for offering in offerings[:2]:  # Map each student to first 2 offerings
                    mapping, created = StudentMapping.objects.get_or_create(
                        student=student,
                        course_offering=offering,
                        defaults={
                            'is_active': True,
                            'attendance_percentage': 85.0,
                        }
                    )
                    if created:
                        self.stdout.write(f'Created student mapping: {student.usn} - {offering.course_structure.course.course_code}')
                        
        except Exception as e:
            self.stdout.write(f'Error creating student mappings: {e}')

    def create_course_registrations(self):
        try:
            students = Student.objects.all()[:4]
            elective_offerings = CourseOffering.objects.filter(
                course_structure__is_elective=True
            )[:2]  # Get first 2 elective offerings
            
            if not students or not elective_offerings:
                self.stdout.write('No students or elective offerings found.')
                return
            
            for student in students:
                for i, offering in enumerate(elective_offerings):
                    registration, created = CourseRegistration.objects.get_or_create(
                        student=student,
                        course_offering=offering,
                        defaults={
                            'registration_date': date.today(),
                            'status': 'registered',
                            'course_type': 'elective',
                            'priority': i + 1,
                            'remarks': f'Elective registration for {offering.course_structure.course.course_name}',
                        }
                    )
                    if created:
                        self.stdout.write(f'Created course registration: {student.usn} - {offering.course_structure.course.course_code}')
                        
        except Exception as e:
            self.stdout.write(f'Error creating course registrations: {e}')
