from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.home, name='home'),
    path('generate/', views.ConfigGenerateView.as_view(), name='config_generate'),
    path('generate/<int:template_id>/', views.ConfigGenerateView.as_view(), name='config_generate_template'),
    path('configs/', views.ConfigListView.as_view(), name='config_list'),
    path('config/<int:pk>/', views.ConfigDetailView.as_view(), name='config_detail'),
    path('config/<int:pk>/download/', views.download_config, name='config_download'),
    path('config/<int:pk>/delete/', views.ConfigDeleteView.as_view(), name='config_delete'),
]