from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .serializers import ForwardGeocodingSerializer
from .throttles import ForwardGeocodingThrottle
from .services.search_cache import forward_geocode_cached


class ForwardGeocodingAPIView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [ForwardGeocodingThrottle]

    def get(self, request):
        serializer = ForwardGeocodingSerializer(
            data=request.query_params
        )
        serializer.is_valid(raise_exception=True)

        query = serializer.validated_data["query"]

        results = forward_geocode_cached(query=query)

        return Response({
            "query": query,
            "count": len(results),
            "results": results,
        })