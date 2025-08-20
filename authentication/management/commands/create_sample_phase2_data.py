from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
from students.models import StdProfileGroup, Section, Student, StudentSemesterMap
from faculty.models import FacProfileGroup, Faculty
from institution.models import School, SPBGroup
from academic.models import SPBGroupSemester
from authentication.models import User, UserRole

class Command(BaseCommand):
    help = 'Create sample student and faculty data for Phase 2'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating Phase 2 sample data...'))
        
        # Create sections
        self.create_sections()
        
        # Create sample faculty data
        self.create_sample_faculty()
        
        # Create sample student data
        self.create_sample_students()
        
        self.stdout.write(self.style.SUCCESS('Phase 2 sample data created successfully!'))

    def create_sections(self):
        sections = ['A', 'B', 'C', 'D']
        
        for section_name in sections:
            section, created = Section.objects.get_or_create(
                name=section_name,
                defaults={
                    'description': f'Section {section_name}',
                    'capacity': 60
                }
            )
            if created:
                self.stdout.write(f'Created section: {section_name}')

    def create_sample_faculty(self):
        try:
            # Get schools
            soe = School.objects.get(nickname='SOE')
            som = School.objects.get(nickname='SOM')
            
            # Create faculty profile groups
            male_profile, _ = FacProfileGroup.objects.get_or_create(gender='male')
            female_profile, _ = FacProfileGroup.objects.get_or_create(gender='female')
            
            # Sample faculty data
            faculty_data = [
                {
                    'name': 'Dr. Rajesh Kumar',
                    'email': 'rajesh.kumar@erp.edu',
                    'phone': '+919876543210',
                    'school': soe,
                    'fac_profile_group': male_profile,
                    'employee_id': 'FAC001',
                    'designation': 'Professor',
                    'department': 'Computer Science',
                    'date_of_joining': date(2010, 8, 15),
                    'qualification': 'Ph.D. in Computer Science',
                    'specialization': 'Machine Learning, Data Science',
                    'experience_years': 15,
                    'employment_status': 'permanent',
                    'is_hod': True,
                    'office_room': 'CS-301'
                },
                {
                    'name': 'Dr. Priya Sharma',
                    'email': 'priya.sharma@erp.edu',
                    'phone': '+919876543211',
                    'school': soe,
                    'fac_profile_group': female_profile,
                    'employee_id': 'FAC002',
                    'designation': 'Associate Professor',
                    'department': 'Computer Science',
                    'date_of_joining': date(2015, 1, 10),
                    'qualification': 'Ph.D. in Software Engineering',
                    'specialization': 'Software Engineering, Web Development',
                    'experience_years': 10,
                    'employment_status': 'permanent',
                    'office_room': 'CS-302'
                },
                {
                    'name': 'Prof. Amit Verma',
                    'email': 'amit.verma@erp.edu',
                    'phone': '+919876543212',
                    'school': som,
                    'fac_profile_group': male_profile,
                    'employee_id': 'FAC003',
                    'designation': 'Assistant Professor',
                    'department': 'Management Studies',
                    'date_of_joining': date(2018, 7, 1),
                    'qualification': 'MBA, Ph.D. in Management',
                    'specialization': 'Operations Management, Supply Chain',
                    'experience_years': 7,
                    'employment_status': 'permanent',
                    'is_hod': True,
                    'office_room': 'MG-201'
                }
            ]
            
            for fac_data in faculty_data:
                faculty, created = Faculty.objects.get_or_create(
                    email=fac_data['email'],
                    defaults=fac_data
                )
                if created:
                    self.stdout.write(f'Created faculty: {faculty.name}')
                    
                    # Create user account for faculty
                    try:
                        faculty_role = UserRole.objects.get(role='faculty')
                        user, user_created = User.objects.get_or_create(
                            email=faculty.email,
                            defaults={
                                'user_role': faculty_role,
                                'linked_faculty_id': faculty.id,
                            }
                        )
                        if user_created:
                            user.set_password('faculty123')
                            user.save()
                            self.stdout.write(f'Created user account for: {faculty.name}')
                    except UserRole.DoesNotExist:
                        pass
        
        except School.DoesNotExist:
            self.stdout.write('Required schools not found. Run setup_initial_data first.')

    def create_sample_students(self):
        try:
            # Get required objects
            soe = School.objects.get(nickname='SOE')
            spb_group = SPBGroup.objects.filter(school=soe).first()
            sections = list(Section.objects.all()[:2])  # Get first 2 sections
            
            if not spb_group or not sections:
                self.stdout.write('Required SPB group or sections not found')
                return
            
            # Get current semester
            current_semester = SPBGroupSemester.objects.filter(
                spb_group=spb_group
            ).first()
            
            # Create student profile groups
            male_profile, _ = StdProfileGroup.objects.get_or_create(
                gender='male',
                join_year=2024,
                defaults={
                    'phone': '+919876543220',
                    'dob': date(2002, 5, 15),
                    'address': '123 Main Street, City'
                }
            )
            
            female_profile, _ = StdProfileGroup.objects.get_or_create(
                gender='female',
                join_year=2024,
                defaults={
                    'phone': '+919876543221',
                    'dob': date(2002, 8, 20),
                    'address': '456 Oak Avenue, City'
                }
            )
            
            # Sample student data
            student_data = [
                {
                    'usn': '1SOE24CS001',
                    'name': 'Arjun Patel',
                    'email': 'arjun.patel@student.erp.edu',
                    'spb_group': spb_group,
                    'current_spb_group_semester': current_semester,
                    'current_section': sections[0],
                    'std_profile_group': male_profile,
                    'admission_date': date(2024, 8, 1),
                },
                {
                    'usn': '1SOE24CS002',
                    'name': 'Kavya Sharma',
                    'email': 'kavya.sharma@student.erp.edu',
                    'spb_group': spb_group,
                    'current_spb_group_semester': current_semester,
                    'current_section': sections[0],
                    'std_profile_group': female_profile,
                    'admission_date': date(2024, 8, 1),
                },
                {
                    'usn': '1SOE24CS003',
                    'name': 'Ravi Kumar',
                    'email': 'ravi.kumar@student.erp.edu',
                    'spb_group': spb_group,
                    'current_spb_group_semester': current_semester,
                    'current_section': sections[1],
                    'std_profile_group': male_profile,
                    'admission_date': date(2024, 8, 1),
                },
                {
                    'usn': '1SOE24CS004',
                    'name': 'Sneha Reddy',
                    'email': 'sneha.reddy@student.erp.edu',
                    'spb_group': spb_group,
                    'current_spb_group_semester': current_semester,
                    'current_section': sections[1],
                    'std_profile_group': female_profile,
                    'admission_date': date(2024, 8, 1),
                }
            ]
            
            for std_data in student_data:
                student, created = Student.objects.get_or_create(
                    usn=std_data['usn'],
                    defaults=std_data
                )
                if created:
                    self.stdout.write(f'Created student: {student.name} ({student.usn})')
                    
                    # Create semester mapping
                    if current_semester:
                        semester_map, map_created = StudentSemesterMap.objects.get_or_create(
                            student=student,
                            spb_group_semester=current_semester,
                            defaults={
                                'enrollment_date': student.admission_date,
                                'status': 'enrolled'
                            }
                        )
                        if map_created:
                            self.stdout.write(f'Created semester mapping for: {student.usn}')
                    
                    # Create user account for student
                    try:
                        student_role = UserRole.objects.get(role='student')
                        user, user_created = User.objects.get_or_create(
                            email=student.email,
                            defaults={
                                'user_role': student_role,
                                'linked_student_usn': student.usn,
                            }
                        )
                        if user_created:
                            user.set_password('student123')
                            user.save()
                            self.stdout.write(f'Created user account for: {student.usn}')
                    except UserRole.DoesNotExist:
                        pass
                        
        except (School.DoesNotExist, SPBGroup.DoesNotExist):
            self.stdout.write('Required objects not found. Run setup_initial_data first.')
