from django.urls import path

from .views import ServicePeriodsAPIView

app_name = "billings"

urlpatterns = [
    path(
        "service_periods/<uuid:tenancy_id>/",
        ServicePeriodsAPIView.as_view(),
        name="service-periods",
    ),
]
