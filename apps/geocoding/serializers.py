from rest_framework import serializers


class ReverseGeocodingSerializer(serializers.Serializer):

    latitude = serializers.FloatField(
        min_value=-90,
        max_value=90
    )

    longitude = serializers.FloatField(
        min_value=-180,
        max_value=180
    )



class ForwardGeocodingSerializer(serializers.Serializer):
    query = serializers.CharField(
        min_length=3,
        max_length=200,
        trim_whitespace=True,
    )