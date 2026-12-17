from rest_framework.generics import ListAPIView
from rest_framework.permissions import DjangoModelPermissions
from rest_framework.exceptions import ValidationError
from rest_framework.fields import DateField

from .models import TenancyServicePeriod
from .serializers import TenancyServicePeriodSerializer

    
class ServicePeriodsAPIView(ListAPIView):
    serializer_class = TenancyServicePeriodSerializer
    permission_classes = [DjangoModelPermissions]

    def get_queryset(self):
        return TenancyServicePeriod.objects.filter(
            tenancy_id=self.kwargs["tenancy_id"],
        )

    def filter_queryset(self, queryset):
        # Validate query parameters for start_date and end_date
        params = self.request.query_params
        date_field = DateField()
        try:
            start_date = (
                date_field.to_internal_value(params["start_date"])
                if params.get("start_date")
                else None
            )

            end_date = (
                date_field.to_internal_value(params["end_date"])
                if params.get("end_date")
                else None
            )

        except ValidationError:
            raise ValidationError({"date": "Invalid date format. Expected YYYY-MM-DD."})
        if start_date and end_date and start_date > end_date:
            raise ValidationError({"date": "Start date cannot be after end date."})

        # Filter the queryset based on the provided start_date and end_date
        if start_date:
            queryset = queryset.filter(end_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(start_date__lte=end_date)

        return queryset
