from django.urls import path
from . import views

urlpatterns = [
    # Faculty Profile Group endpoints
    path('profile-groups/', views.FacProfileGroupListCreateView.as_view(), name='fac-profile-group-list-create'),
    path('profile-groups/<int:pk>/', views.FacProfileGroupRetrieveUpdateDestroyView.as_view(), name='fac-profile-group-detail'),
    
    # Faculty endpoints
    path('', views.FacultyListCreateView.as_view(), name='faculty-list-create'),
    path('<int:pk>/', views.FacultyRetrieveUpdateDestroyView.as_view(), name='faculty-detail'),
    path('<int:pk>/create-account/', views.create_faculty_user_account, name='create-faculty-user-account'),
    path('<int:pk>/set-hod/', views.set_hod, name='set-hod'),
    
    # Utility endpoints
    path('by-school/<int:school_id>/', views.faculty_by_school, name='faculty-by-school'),
    path('hods/', views.hods_list, name='hods-list'),
    
    # Statistics
    path('stats/', views.faculty_stats, name='faculty-stats'),
]
