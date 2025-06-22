from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.conf import settings

class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        # 1) Try standard “Authorization: Bearer” header first
        header = self.get_header(request)
        raw_token = None

        if header is not None:
            raw_token = self.get_raw_token(header)
        else:
            # 2) Fallback to cookie
            cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE')
            if cookie_name:
                raw_token = request.COOKIES.get(cookie_name)

        # If no token anywhere, bail out
        if not raw_token:
            return None

        # 3) Validate—but catch any errors and return None
        try:
            validated_token = self.get_validated_token(raw_token)
        except (InvalidToken, TokenError):
            # Invalid/expired token → skip authentication instead of 401
            return None

        # 4) Return user+token as usual
        return self.get_user(validated_token), validated_token
