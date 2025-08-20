from django.urls import path
from . import views

urlpatterns = [
    # Academic Year endpoints
    path('years/', views.AcademicYearListCreateView.as_view(), name='academic-year-list-create'),
    path('years/<int:pk>/', views.AcademicYearRetrieveUpdateDestroyView.as_view(), name='academic-year-detail'),
    path('years/<int:pk>/set-active/', views.set_active_academic_year, name='set-active-academic-year'),
    
    # Semester endpoints
    path('semesters/', views.SemesterListCreateView.as_view(), name='semester-list-create'),
    path('semesters/<int:pk>/', views.SemesterRetrieveUpdateDestroyView.as_view(), name='semester-detail'),
    
    # SPB Group Semester endpoints
    path('group-semesters/', views.SPBGroupSemesterListCreateView.as_view(), name='spb-group-semester-list-create'),
    path('group-semesters/<int:pk>/', views.SPBGroupSemesterRetrieveUpdateDestroyView.as_view(), name='spb-group-semester-detail'),
    
    # Statistics
    path('stats/', views.academic_stats, name='academic-stats'),
]
