# ERP Backend - Django API

This is a comprehensive Django REST API backend for an Educational Resource Planning (ERP) system with multi-phase implementation.

## Features

- **JWT-based Authentication** with role-based access control (Admin, Faculty, Student)
- **Phase 1**: Institution Setup (Schools, Programs, Admission Batches, SPB Groups)
- **Phase 1**: Academic Calendar (Academic Years, Semesters, SPB Group Semesters)
- **Comprehensive API** with proper serialization and filtering
- **Django Admin** interface for data management
- **Initial Data Setup** with management commands

## Tech Stack

- Django 5.2.5
- Django REST Framework 3.16.1
- Simple JWT for authentication
- SQLite (development) / PostgreSQL (production ready)
- Python 3.12+

## Quick Start

### 1. Setup Environment

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Run migrations
python manage.py migrate

# Create initial data (user roles, sample data, admin user)
python manage.py setup_initial_data
```

### 3. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`

## API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/profile/` - Get user profile
- `GET /api/auth/dashboard/` - Role-based dashboard
- `GET /api/auth/roles/` - List user roles

### Institution Management
- `GET/POST /api/institution/schools/` - Schools CRUD
- `GET/POST /api/institution/programs/` - Programs CRUD
- `GET/POST /api/institution/batches/` - Admission Batches CRUD
- `GET/POST /api/institution/spb-groups/` - SPB Groups CRUD
- `GET /api/institution/stats/` - Institution statistics

### Academic Calendar
- `GET/POST /api/academic/years/` - Academic Years CRUD
- `GET/POST /api/academic/semesters/` - Semesters CRUD
- `GET/POST /api/academic/group-semesters/` - SPB Group Semesters CRUD
- `GET /api/academic/stats/` - Academic statistics
- `POST /api/academic/years/{id}/set-active/` - Set active academic year

## Default Users

After running `setup_initial_data`, the following user is created:

- **Admin User**: 
  - Email: `admin@erp.edu`
  - Password: `admin123`
  - Role: admin

## User Roles

1. **Admin**: Full system access, can manage all data
2. **Faculty**: Teaching-related access, can manage courses and students
3. **Student**: Learning access, can view courses and own data

## API Usage Examples

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@erp.edu","password":"admin123"}'
```

### Get Schools (with authentication)
```bash
# First get token from login response
TOKEN="your_access_token_here"

curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/institution/schools/
```

### Create a New School
```bash
curl -X POST http://localhost:8000/api/institution/schools/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"School of Arts","nickname":"SOA","desc":"Arts and Humanities"}'
```

## Database Schema

The system follows the provided database schema with the following main entities:

### Phase 1 - Foundation
- **Institution**: Schools, Programs, Admission Batches, SPB Groups
- **Academic Calendar**: Academic Years, Semesters, SPB Group Semesters

### Future Phases (TODO)
- **Phase 2**: Student and Faculty Management
- **Phase 3**: Curriculum and Course Management
- **Phase 4**: Timetable and Attendance Management

## Configuration

### Environment Variables (.env)
```
SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
JWT_SECRET_KEY=your-jwt-secret
ACCESS_TOKEN_LIFETIME=60
REFRESH_TOKEN_LIFETIME=1440
```

### PostgreSQL Setup (Production)
```
DATABASE_URL=postgresql://username:password@localhost:5432/erp_db
```

## Django Admin

Access the Django admin interface at `http://localhost:8000/admin/`
- Username: `admin@erp.edu`
- Password: `admin123`

## Development

### Adding New Apps
1. Create new Django app: `python manage.py startapp app_name`
2. Add to `INSTALLED_APPS` in settings
3. Create models, serializers, views, and URLs
4. Run migrations: `python manage.py makemigrations && python manage.py migrate`

### Running Tests
```bash
python manage.py test
```

## API Documentation

The API follows REST conventions with:
- Proper HTTP status codes
- JSON responses
- Pagination for list endpoints
- Filtering and search capabilities
- Comprehensive error handling

## Security Features

- JWT token-based authentication
- Role-based access control
- CORS configuration
- Secure password hashing
- Input validation and sanitization

## Next Steps

1. Implement Phase 2: Student and Faculty Management
2. Add comprehensive test coverage
3. Add API documentation with Swagger/OpenAPI
4. Implement advanced filtering and search
5. Add file upload capabilities
6. Set up production deployment

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.
