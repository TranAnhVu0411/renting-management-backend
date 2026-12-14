from django.urls import path

from .views import TenancyDetailAPIView

app_name = "contracts"

urlpatterns = [
    path(
        "tenancy/<uuid:pk>",
        TenancyDetailAPIView.as_view(),
        name="tenancy-detail",
    ),
]
