from rest_framework import permissions


class IsActiveUser(permissions.BasePermission):
    """
    Custom permission to only allow active users to access views.
    """
    message = "Your account is not active. Please verify your email."
    
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_active
        )


class HasAcceptedTerms(permissions.BasePermission):
    """
    Custom permission to only allow users who have accepted terms.
    """
    message = "You must accept the terms and conditions to access this resource."
    
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.accepted_terms
        )


class IsNotDeleted(permissions.BasePermission):
    """
    Custom permission to only allow non-deleted users.
    """
    message = "This account has been deleted."
    
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            not request.user.is_deleted
        )


class IsVerifiedUser(permissions.BasePermission):
    """
    Custom permission to only allow verified users.
    """
    message = "Your account is not verified."
    
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_verified
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object or admin users to access it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Admin users can access any object
        if request.user.is_staff or request.user.user_type == 'admin':
            return True
        
        # Users can only access their own objects
        return obj == request.user or (hasattr(obj, 'user') and obj.user == request.user)


# Composite permissions for common use cases
class ActiveUserWithTerms(permissions.BasePermission):
    """
    Composite permission: Active user who has accepted terms and is not deleted
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        return (
            request.user.is_active and
            request.user.accepted_terms and
            not request.user.is_deleted
        )
    
    def get_permission_message(self, request):
        if not request.user.is_active:
            return "Your account is not active. Please verify your email."
        elif not request.user.accepted_terms:
            return "You must accept the terms and conditions to access this resource."
        elif request.user.is_deleted:
            return "This account has been deleted."
        return "Permission denied."
