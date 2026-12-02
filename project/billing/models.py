import uuid
from django.db import models
from django.utils import timezone
from contracts.models import Tenancy
from properties.models import RoomMeter
from tenants.models import Tenant


class TenancyTenantPeriod(models.Model):
    class Role(models.TextChoices):
        PRIMARY = "primary", "Chính"
        CO_TENANT = "co-tenant", "Ở ghép"

    class Meta:
        verbose_name_plural = "Tenancy Tenant Periods"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenancy = models.ForeignKey(
        Tenancy,
        on_delete=models.CASCADE,
        help_text="Hợp đồng thuê",
    )
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, help_text="Người thuê")
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        help_text="Vai trò của người thuê trong hợp đồng",
    )
    note = models.TextField(help_text="Ghi chú", null=True, blank=True)
    start_date = models.DateField(help_text="Ngày bắt đầu thuê")
    end_date = models.DateField(help_text="Ngày kết thúc thuê")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, help_text="Ngày cập nhật")

    def __str__(self):
        return f"Tenancy Tenant Period ({self.id})"


class TenancyServicePeriod(models.Model):
    class Service(models.TextChoices):
        LAUNDRY = "laundry", "Giặt là"
        PARKING = "parking", "Gửi xe"
        INTERNET = "internet", "Internet"
        CLEANER = "cleaner", "Dọn dẹp"
        WATER_FIXED = "water_fixed", "Nước (cố định)"
        WATER_METERED = "water_metered", "Nước (theo đồng hồ)"
        ELECTRICITY = "electricity", "Điện"

    class Meta:
        verbose_name_plural = "Tenancy Service Periods"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenancy = models.ForeignKey(
        Tenancy,
        on_delete=models.CASCADE,
        help_text="Hợp đồng thuê",
    )
    service = models.CharField(
        max_length=50,
        help_text="Tên dịch vụ",
        choices=Service.choices,
    )
    price = models.PositiveIntegerField(
        help_text="Giá dịch vụ",
        null=True,
        blank=True,
    )
    note = models.TextField(help_text="Ghi chú", null=True, blank=True)
    start_date = models.DateField(help_text="Ngày bắt đầu tính phí dịch vụ")
    end_date = models.DateField(help_text="Ngày kết thúc tính phí dịch vụ")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, help_text="Ngày cập nhật")

    def __str__(self):
        return f"Tenancy Service Period ({self.id})"


class TenancyVehiclePeriod(models.Model):
    class Meta:
        verbose_name_plural = "Tenancy Vehicle Periods"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenancy = models.ForeignKey(
        Tenancy,
        on_delete=models.CASCADE,
        help_text="Hợp đồng thuê",
    )
    license_plate = models.CharField(max_length=20, help_text="Biển số xe")
    note = models.TextField(help_text="Ghi chú", null=True, blank=True)
    start_date = models.DateField(help_text="Ngày bắt đầu gửi xe")
    end_date = models.DateField(help_text="Ngày kết thúc gửi xe")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, help_text="Ngày cập nhật")

    def __str__(self):
        return f"Tenancy Vehicle Period ({self.id})"


class MeterLog(models.Model):
    class Meta:
        verbose_name_plural = "Meter Logs"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    meter = models.ForeignKey(
        RoomMeter,
        on_delete=models.CASCADE,
        help_text="Đồng hồ",
    )
    meter_reading = models.PositiveIntegerField(help_text="Chỉ số đồng hồ")
    created_at = models.DateField(default=timezone.now, help_text="Ngày tạo")
    note = models.TextField(help_text="Ghi chú", null=True, blank=True)

    def __str__(self):
        return f"Meter Log ({self.id})"


class TenancyBilling(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Bản nháp"
        FINALIZE = "finalize", "Đã chốt"
        CANCELLED = "cancelled", "Đã hủy"

    class Meta:
        verbose_name_plural = "Tenancy Billings"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenancy = models.ForeignKey(
        Tenancy,
        on_delete=models.CASCADE,
        help_text="Hợp đồng thuê",
    )
    # Billing datetime
    billing_month = models.DateField(help_text="Tháng tính tiền")
    billing_start_date = models.DateField(help_text="Ngày bắt đầu tính tiền")
    billing_end_date = models.DateField(help_text="Ngày kết thúc tính tiền")
    # Billing amounts
    rent_amount = models.PositiveIntegerField(help_text="Tiền thuê")
    electricity_amount = models.PositiveIntegerField(help_text="Tiền điện")
    water_amount = models.PositiveIntegerField(help_text="Tiền nước")
    service_amount = models.PositiveIntegerField(help_text="Tiền dịch vụ")
    additional_fee_amount = models.JSONField(
        help_text="Các khoản phí phát sinh", default=list, blank=True
    )
    total_amount = models.PositiveIntegerField(help_text="Tổng số tiền")
    calculation_breakdown = models.JSONField(
        help_text="Chi tiết tính toán", default=dict, blank=True
    )
    # Billing status
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        help_text="Trạng thái hóa đơn",
    )
    is_paid = models.BooleanField(default=False, help_text="Đã thanh toán")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, help_text="Ngày cập nhật")

    def __str__(self):
        return f"Tenancy Billing ({self.id}) for Tenancy ({self.tenancy.id}) in {self.billing_month.strftime('%B %Y')}"


class TenancyBillingPolicy(models.Model):
    class Meta:
        verbose_name_plural = "Tenancy Billing Policies"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    billing = models.OneToOneField(
        TenancyBilling,
        on_delete=models.CASCADE,
        help_text="Hóa đơn thuê",
    )
    policies = models.JSONField(
        help_text="Các chính sách tính tiền", default=dict, blank=True
    )

    def __str__(self):
        return f"Tenancy Billing Policy ({self.id}) for Billing ({self.billing.id})"


class TenancyBillingMeterReading(models.Model):
    class Meta:
        verbose_name_plural = "Tenancy Billing Meter Readings"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    billing = models.OneToOneField(
        TenancyBilling,
        on_delete=models.CASCADE,
        help_text="Hóa đơn thuê",
    )
    start_electricity_log = models.ForeignKey(
        MeterLog,
        on_delete=models.CASCADE,
        related_name="+",
        help_text="Chỉ số điện bắt đầu",
    )
    end_electricity_log = models.ForeignKey(
        MeterLog,
        on_delete=models.CASCADE,
        related_name="+",
        help_text="Chỉ số điện kết thúc",
    )
    start_water_log = models.ForeignKey(
        MeterLog,
        on_delete=models.CASCADE,
        related_name="+",
        help_text="Chỉ số nước bắt đầu",
    )
    end_water_log = models.ForeignKey(
        MeterLog,
        on_delete=models.CASCADE,
        related_name="+",
        help_text="Chỉ số nước kết thúc",
    )

    def __str__(self):
        return (
            f"Tenancy Billing Meter Reading ({self.id}) for Billing ({self.billing.id})"
        )
