from rest_framework_simplejwt.authentication import JWTAuthentication
from django.conf import settings


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE')
        header = self.get_header(request)
        raw_token = None



        if header is not None:
            raw_token = self.get_raw_token(header)
        elif cookie_name and cookie_name in request.COOKIES:
            raw_token = request.COOKIES.get(cookie_name)
        else:
            return None

        if raw_token is None:
            return None

        validated_token = self.get_validated_token(raw_token)
        return self.get_user(validated_token), validated_token

