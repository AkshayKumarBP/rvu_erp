from django.urls import path
from . import views

urlpatterns = [
    # Student Profile Group endpoints
    path('profile-groups/', views.StdProfileGroupListCreateView.as_view(), name='std-profile-group-list-create'),
    path('profile-groups/<int:pk>/', views.StdProfileGroupRetrieveUpdateDestroyView.as_view(), name='std-profile-group-detail'),
    
    # Section endpoints
    path('sections/', views.SectionListCreateView.as_view(), name='section-list-create'),
    path('sections/<int:pk>/', views.SectionRetrieveUpdateDestroyView.as_view(), name='section-detail'),
    
    # Student endpoints
    path('', views.StudentListCreateView.as_view(), name='student-list-create'),
    path('<str:usn>/', views.StudentRetrieveUpdateDestroyView.as_view(), name='student-detail'),
    path('<str:usn>/progress/', views.StudentProgressView.as_view(), name='student-progress'),
    path('<str:usn>/promote/', views.promote_student, name='promote-student'),
    path('<str:usn>/change-section/', views.change_student_section, name='change-student-section'),
    
    # Section History endpoints
    path('section-history/', views.SectionHistoryListCreateView.as_view(), name='section-history-list-create'),
    path('section-history/<int:pk>/', views.SectionHistoryRetrieveUpdateDestroyView.as_view(), name='section-history-detail'),
    
    # Student Semester Map endpoints
    path('semester-maps/', views.StudentSemesterMapListCreateView.as_view(), name='student-semester-map-list-create'),
    path('semester-maps/<int:pk>/', views.StudentSemesterMapRetrieveUpdateDestroyView.as_view(), name='student-semester-map-detail'),
    
    # Statistics
    path('stats/', views.student_stats, name='student-stats'),
]
