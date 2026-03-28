from django.shortcuts import render

# Create your views here.
import tempfile

from rest_framework.views import APIView
from rest_framework.response import Response

from .serializers import FoodImageSerializer
from .food_model import predict_food


class FoodPredictionView(APIView):

    def post(self, request):

        serializer = FoodImageSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        image = serializer.validated_data["image"]

        with tempfile.NamedTemporaryFile(delete=False) as temp:

            for chunk in image.chunks():
                temp.write(chunk)

            image_path = temp.name

        result = predict_food(image_path)

        return Response(result)