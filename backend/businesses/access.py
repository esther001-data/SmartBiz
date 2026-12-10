from rest_framework.exceptions import PermissionDenied

from .models import Business, BusinessMembership


def get_primary_business(user):
    membership = (
        BusinessMembership.objects.filter(user=user)
        .select_related("business")
        .order_by("business_id")
        .first()
    )
    if membership is None:
        raise PermissionDenied("Create a business profile before managing business data.")
    return membership.business


def businesses_for_user(user):
    return Business.objects.filter(memberships__user=user)
