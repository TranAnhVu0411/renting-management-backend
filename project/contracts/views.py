from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import DjangoModelPermissions

from .models import Tenancy
from .serializers import TenancyDetailSerializer


class TenancyDetailAPIView(RetrieveAPIView):
    queryset = Tenancy.objects.all()
    serializer_class = TenancyDetailSerializer
    permission_classes = [DjangoModelPermissions]
