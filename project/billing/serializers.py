from rest_framework import serializers

from .models import TenancyServicePeriod


class TenancyServicePeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = TenancyServicePeriod
        fields = "__all__"
