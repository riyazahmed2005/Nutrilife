from django.urls import path
from .views import GenerateDayPlan
from .week_plan_backend import week_plan_view

urlpatterns = [

    path("day-plan/", GenerateDayPlan.as_view(),name="day-plan"),
    path("week-plan/", week_plan_view, name="week-plan"),

]