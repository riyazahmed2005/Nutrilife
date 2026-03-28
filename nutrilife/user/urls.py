from django.urls import path
from .views import RegisterView, LoginView, FamilyMemberView,FamilyMemberDetailView

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('family/', FamilyMemberView.as_view()),
    path('family/<int:pk>/', FamilyMemberDetailView.as_view()),
]