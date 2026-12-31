from rest_framework.throttling import UserRateThrottle


class ReverseGeocodingThrottle(UserRateThrottle):
    scope = "reverse_geocoding"

class ForwardGeocodingThrottle(UserRateThrottle):
    scope = "forward_geocoding"