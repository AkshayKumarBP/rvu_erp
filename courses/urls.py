from django.urls import path
from . import views

urlpatterns = [
    # Course endpoints
    path('', views.CourseListCreateView.as_view(), name='course-list-create'),
    path('<int:pk>/', views.CourseRetrieveUpdateDestroyView.as_view(), name='course-detail'),
    
    # SEE Mode endpoints
    path('see-modes/', views.SEEModeListCreateView.as_view(), name='see-mode-list-create'),
    path('see-modes/<int:pk>/', views.SEEModeRetrieveUpdateDestroyView.as_view(), name='see-mode-detail'),
    
    # Course Category endpoints
    path('categories/', views.CourseCategoryListCreateView.as_view(), name='course-category-list-create'),
    path('categories/<int:pk>/', views.CourseCategoryRetrieveUpdateDestroyView.as_view(), name='course-category-detail'),
    
    # Course Structure endpoints
    path('structures/', views.CourseStructureListCreateView.as_view(), name='course-structure-list-create'),
    path('structures/<int:pk>/', views.CourseStructureRetrieveUpdateDestroyView.as_view(), name='course-structure-detail'),
    
    # Course Offering endpoints
    path('offerings/', views.CourseOfferingListCreateView.as_view(), name='course-offering-list-create'),
    path('offerings/<int:pk>/', views.CourseOfferingRetrieveUpdateDestroyView.as_view(), name='course-offering-detail'),
    
    # Faculty Allocation endpoints
    path('allocations/', views.FacultyAllocationListCreateView.as_view(), name='faculty-allocation-list-create'),
    path('allocations/<int:pk>/', views.FacultyAllocationRetrieveUpdateDestroyView.as_view(), name='faculty-allocation-detail'),
    
    # Student Course Mapping endpoints
    path('mappings/', views.StudentMappingListCreateView.as_view(), name='student-mapping-list-create'),
    
    # Course Registration endpoints
    path('registrations/', views.CourseRegistrationListCreateView.as_view(), name='course-registration-list-create'),
    path('registrations/<int:pk>/', views.CourseRegistrationRetrieveUpdateDestroyView.as_view(), name='course-registration-detail'),
    path('registrations/<int:registration_id>/approve/', views.approve_registration, name='approve-registration'),
    
    # Analytics endpoints
    path('stats/', views.course_stats, name='course-stats'),
    path('faculty-workload/', views.faculty_workload, name='faculty-workload'),
]
