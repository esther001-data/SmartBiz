from rest_framework import serializers

from .models import Business


class BusinessSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = Business
        fields = (
            "id",
            "name",
            "description",
            "industry",
            "email",
            "phone",
            "address",
            "logo",
            "created_at",
            "updated_at",
            "role",
        )
        read_only_fields = ("id", "created_at", "updated_at", "role")

    def get_role(self, obj):
        membership = obj.memberships.filter(user=self.context["request"].user).first()
        return membership.role if membership else None
