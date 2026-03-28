from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from user.models import FamilyMember
from .gemini_service import generate_day_plan


class GenerateDayPlan(APIView):

    permission_classes = [IsAuthenticated]  # ✅ Fixed: was [] which broke request.user.profile

    def post(self, request):

        members = FamilyMember.objects.filter(profile=request.user.profile)

        family_size = members.count()

        health = []
        avoid = []

        for m in members:
            health.extend(m.health_conditions or [])
            avoid.extend(m.dietary_restrictions or [])

        data = {
            "family_size": family_size,
            "health_conditions": health,
            "avoid_foods": avoid
        }

        plan = generate_day_plan(data)

        return Response({"plan": plan})