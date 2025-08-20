from django.core.management.base import BaseCommand
from authentication.models import UserRole, User
from institution.models import School, Program, AdmissionBatch, SPBGroup
from academic.models import AcademicYear, Semester
from datetime import date

class Command(BaseCommand):
    help = 'Create initial user roles and sample data for the ERP system'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Setting up initial data...'))
        
        # Create user roles
        self.create_user_roles()
        
        # Create sample institution data
        self.create_sample_schools()
        self.create_sample_programs()
        self.create_sample_batches()
        self.create_sample_spb_groups()
        
        # Create sample academic data
        self.create_sample_academic_years()
        self.create_sample_semesters()
        
        # Create admin user
        self.create_admin_user()
        
        self.stdout.write(self.style.SUCCESS('Initial data setup completed!'))

    def create_user_roles(self):
        roles = [
            {'role': 'admin', 'desc': 'System administrator with full access'},
            {'role': 'faculty', 'desc': 'Faculty member with teaching privileges'},
            {'role': 'student', 'desc': 'Student with learning access'}
        ]
        
        for role_data in roles:
            role, created = UserRole.objects.get_or_create(
                role=role_data['role'],
                defaults={'desc': role_data['desc']}
            )
            if created:
                self.stdout.write(f'Created user role: {role.role}')
            else:
                self.stdout.write(f'User role already exists: {role.role}')

    def create_sample_schools(self):
        schools = [
            {'name': 'School of Engineering', 'nickname': 'SOE', 'desc': 'Engineering and Technology'},
            {'name': 'School of Management', 'nickname': 'SOM', 'desc': 'Business and Management Studies'},
            {'name': 'School of Science', 'nickname': 'SOS', 'desc': 'Pure and Applied Sciences'}
        ]
        
        for school_data in schools:
            school, created = School.objects.get_or_create(
                nickname=school_data['nickname'],
                defaults=school_data
            )
            if created:
                self.stdout.write(f'Created school: {school.name}')

    def create_sample_programs(self):
        programs = [
            {'name': 'Bachelor of Technology', 'nickname': 'B.Tech'},
            {'name': 'Master of Technology', 'nickname': 'M.Tech'},
            {'name': 'Master of Business Administration', 'nickname': 'MBA'},
            {'name': 'Bachelor of Science', 'nickname': 'B.Sc'},
        ]
        
        for program_data in programs:
            program, created = Program.objects.get_or_create(
                nickname=program_data['nickname'],
                defaults=program_data
            )
            if created:
                self.stdout.write(f'Created program: {program.name}')

    def create_sample_batches(self):
        current_year = date.today().year
        years = [current_year - 3, current_year - 2, current_year - 1, current_year]
        
        for year in years:
            batch, created = AdmissionBatch.objects.get_or_create(year=year)
            if created:
                self.stdout.write(f'Created admission batch: {year}')

    def create_sample_spb_groups(self):
        # Create some sample SPB groups
        try:
            soe = School.objects.get(nickname='SOE')
            btech = Program.objects.get(nickname='B.Tech')
            batch_2024 = AdmissionBatch.objects.get(year=2024)
            
            spb_group, created = SPBGroup.objects.get_or_create(
                school=soe,
                program=btech,
                adm_batch=batch_2024
            )
            if created:
                self.stdout.write(f'Created SPB Group: {spb_group}')
        except Exception as e:
            self.stdout.write(f'Error creating SPB groups: {e}')

    def create_sample_academic_years(self):
        academic_years = [
            {'year_label': '2023-24', 'start_date': date(2023, 7, 1), 'end_date': date(2024, 6, 30)},
            {'year_label': '2024-25', 'start_date': date(2024, 7, 1), 'end_date': date(2025, 6, 30), 'is_active': True},
        ]
        
        for ay_data in academic_years:
            academic_year, created = AcademicYear.objects.get_or_create(
                year_label=ay_data['year_label'],
                defaults=ay_data
            )
            if created:
                self.stdout.write(f'Created academic year: {academic_year.year_label}')

    def create_sample_semesters(self):
        try:
            current_ay = AcademicYear.objects.get(year_label='2024-25')
            
            for sem_num in range(1, 9):  # Create semesters 1-8
                semester, created = Semester.objects.get_or_create(
                    number=sem_num,
                    academic_year=current_ay
                )
                if created:
                    self.stdout.write(f'Created semester: {semester}')
        except AcademicYear.DoesNotExist:
            self.stdout.write('Academic year 2024-25 not found')

    def create_admin_user(self):
        admin_role = UserRole.objects.get(role='admin')
        
        if not User.objects.filter(email='admin@erp.edu').exists():
            admin_user = User.objects.create_user(
                email='admin@erp.edu',
                password='admin123',
                user_role=admin_role,
                is_staff=True,
                is_superuser=True
            )
            self.stdout.write(f'Created admin user: {admin_user.email}')
        else:
            self.stdout.write('Admin user already exists')
