from django import forms
from django.contrib import admin
from django.urls import reverse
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
        self.fields["billing_month"].widget.attrs.update(
            {
                "data-tenancy-billing-start-date-url": reverse(
                    "contracts:tenancy-detail",
                    kwargs={"pk": "00000000-0000-0000-0000-000000000000"},
                )
            }
        )

    class Media:
        js = ("billing/js/tenancy_billing_form.js",)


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
    conditional_fields = {
        "billing_month": "tenancy != ''",
        "billing_start_date": "billing_month != ''",
        "billing_end_date": "billing_month != ''",
    }
    form = TenancyBillingForm
