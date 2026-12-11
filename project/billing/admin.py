from django import forms
from django.contrib import admin
from unfold.admin import ModelAdmin

from billing.models import TenancyBilling
from core.widgets import FlatpickrDateWidget, FlatpickrMonthWidget


class TenancyBillingForm(forms.ModelForm):
    class Meta:
        model = TenancyBilling
        fields = "__all__"
        widgets = {
            "billing_month": FlatpickrMonthWidget(),
            "billing_start_date": FlatpickrDateWidget(),
            "billing_end_date": FlatpickrDateWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["billing_month"].input_formats = [
            "%Y-%m-%d",
        ]


@admin.register(TenancyBilling)
class TenancyBillingAdmin(ModelAdmin):
    list_display = (
        "tenancy",
        "billing_month",
        "electricity_amount",
        "water_amount",
        "service_amount",
        "total_amount",
        "status",
        "is_paid",
    )
    list_filter = ("status", "is_paid")
    fields = (
        "tenancy",
        "billing_month",
        ("billing_start_date", "billing_end_date"),
    )
    form = TenancyBillingForm
