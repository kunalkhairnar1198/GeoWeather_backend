from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .services import build_dashboard_summary
from .serializers import DashboardSummarySerializer


class DashboardSummaryAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        # 1. Identify the logged-in user.
        user = request.user

        # 2. Retrieve dashboard information.
        dashboard_data = build_dashboard_summary(user)

        # 3. Convert the Python data into JSON-compatible data.
        serializer = DashboardSummarySerializer(
            instance=dashboard_data
        )

        # 4. Return the dashboard response.
        return Response(serializer.data)