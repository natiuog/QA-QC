from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('save/', views.save_excel, name='save_excel'),
    path('download/', views.download_excel, name='download_excel'),
    path('upload/', views.upload_excel, name='upload_excel'),
]