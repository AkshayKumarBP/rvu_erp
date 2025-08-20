from django.urls import path
from . import views

urlpatterns = [
    # School endpoints
    path('schools/', views.SchoolListCreateView.as_view(), name='school-list-create'),
    path('schools/<int:pk>/', views.SchoolRetrieveUpdateDestroyView.as_view(), name='school-detail'),
    
    # Program endpoints
    path('programs/', views.ProgramListCreateView.as_view(), name='program-list-create'),
    path('programs/<int:pk>/', views.ProgramRetrieveUpdateDestroyView.as_view(), name='program-detail'),
    
    # Admission Batch endpoints
    path('batches/', views.AdmissionBatchListCreateView.as_view(), name='batch-list-create'),
    path('batches/<int:pk>/', views.AdmissionBatchRetrieveUpdateDestroyView.as_view(), name='batch-detail'),
    
    # SPB Group endpoints
    path('spb-groups/', views.SPBGroupListCreateView.as_view(), name='spb-group-list-create'),
    path('spb-groups/<int:pk>/', views.SPBGroupRetrieveUpdateDestroyView.as_view(), name='spb-group-detail'),
    
    # Statistics
    path('stats/', views.institution_stats, name='institution-stats'),
]
