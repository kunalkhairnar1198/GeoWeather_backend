from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .throttles import ReverseGeocodingThrottle

from .serializers import ReverseGeocodingSerializer
from .services.cache import reverse_geocode_cached


class ReverseGeocodingAPIView(APIView):

    permission_classes = [IsAuthenticated]
    throttle_classes = [ReverseGeocodingThrottle]

    def post(self, request):

        # Step 1: Validate incoming coordinates.
        serializer = ReverseGeocodingSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        # Step 2: Extract validated coordinates.
        latitude = serializer.validated_data["latitude"]
        longitude = serializer.validated_data["longitude"]

        # Step 3: Fetch the address (Redis cache first, then Nominatim).
        result = reverse_geocode_cached(
            latitude=latitude,
            longitude=longitude
        )

        # Step 4: Return the normalized address.
        return Response(result)