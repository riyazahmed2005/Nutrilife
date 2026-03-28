from django.urls import path
from .views import FoodPredictionView

urlpatterns = [

    path(
        "predictfood/",
        FoodPredictionView.as_view(),
        name="predictfood"
    ),

]