from decimal import Decimal, InvalidOperation
from django.utils.formats import get_format
from django import forms
from unfold.widgets import UnfoldAdminTextInputWidget, UnfoldAdminDateWidget


class ThousandsInput(UnfoldAdminTextInputWidget):
    def __init__(self, attrs=None):
        super().__init__(
            attrs={"inputmode": "decimal", "data-thousands": "1", **(attrs or {})}
        )

    class Media:
        js = ("core/js/thousands_input.js",)

    @staticmethod
    def _seps():
        return (
            get_format("THOUSAND_SEPARATOR", use_l10n=True),
            get_format("DECIMAL_SEPARATOR", use_l10n=True),
        )

    def build_attrs(self, base_attrs, extra_attrs=None):
        attrs = super().build_attrs(base_attrs, extra_attrs)
        thousand, decimal = self._seps()
        attrs["data-thousand-sep"] = thousand
        attrs["data-decimal-sep"] = decimal
        return attrs

    def format_value(self, value):
        if value in (None, ""):
            return ""
        thousand, decimal = self._seps()
        try:
            text = f"{Decimal(str(value)):,}"  # dạng chuẩn: 1,234.5
        except InvalidOperation:
            return str(value)
        return text.translate(str.maketrans({",": thousand, ".": decimal}))

    def value_from_datadict(self, data, files, name):
        value = super().value_from_datadict(data, files, name)
        if not isinstance(value, str):
            return value
        thousand, decimal = self._seps()
        return value.replace(thousand, "").replace(decimal, ".")


class LocalizedDateInputWidget(UnfoldAdminDateWidget):
    """
    Date input widget with localized placeholder
    and automatic date formatting.
    """

    def __init__(self, attrs=None, format=None):
        attrs = {
            **(attrs or {}),
            "data-date-input-mask": "true",
        }

        super().__init__(
            attrs=attrs,
            format=format,
        )

    class Media(UnfoldAdminDateWidget.Media):
        js = [
            *UnfoldAdminDateWidget.Media.js,
            "core/js/localized_date_input.js",
        ]


UNFOLD_INPUT_CLASSES = (
    "border border-base-200 bg-white font-medium min-w-20 "
    "placeholder-base-400 rounded-default shadow-xs "
    "text-font-default-light text-sm "
    "focus:outline-2 focus:-outline-offset-2 "
    "focus:outline-primary-600 "
    "group-[.errors]:border-red-600 "
    "aria-invalid:border-red-600 "
    "focus:group-[.errors]:outline-red-600 "
    "focus:aria-invalid:outline-red-600 "
    "dark:bg-base-900 dark:border-base-700 "
    "dark:text-font-default-dark "
    "dark:group-[.errors]:border-red-500 "
    "dark:aria-invalid:border-red-500 "
    "dark:focus:group-[.errors]:outline-red-500 "
    "dark:focus:aria-invalid:outline-red-500 "
    "dark:scheme-dark "
    "group-[.primary]:border-transparent "
    "disabled:!bg-base-50 dark:disabled:!bg-base-800 "
    "px-3 py-2 w-full max-w-2xl"
)


class FlatpickrDateWidget(forms.DateInput):
    """
    Date input widget powered by Flatpickr
    and styled consistently with Django Unfold.
    """

    template_name = "core/widgets/flatpickr_date.html"
    input_type = "text"

    def __init__(self, attrs=None, format="%Y-%m-%d"):
        attrs = {
            **(attrs or {}),
            "class": (f"{UNFOLD_INPUT_CLASSES} " "unfold-flatpickr-date"),
            "autocomplete": "off",
            "placeholder": "Chọn ngày",
        }

        super().__init__(attrs=attrs, format=format)

    class Media:
        css = {
            "all": [
                "core/vendor/flatpickr/flatpickr.min.css",
                "core/css/flatpickr_unfold.css",
            ],
        }

        js = [
            "core/vendor/flatpickr/flatpickr.min.js",
            "core/vendor/flatpickr/l10n/vn.js",
            "core/js/flatpickr_init.js",
        ]


class FlatpickrMonthWidget(forms.DateInput):
    """
    Month input widget powered by Flatpickr monthSelectPlugin
    and styled consistently with Django Unfold.
    """

    template_name = "core/widgets/flatpickr_month.html"
    input_type = "text"

    def __init__(self, attrs=None, format="%Y-%m-%d"):
        attrs = {
            **(attrs or {}),
            "class": (f"{UNFOLD_INPUT_CLASSES} " "unfold-flatpickr-date"),
            "autocomplete": "off",
            "placeholder": "Chọn tháng",
        }

        super().__init__(attrs=attrs, format=format)

    class Media:
        css = {
            "all": [
                "core/vendor/flatpickr/flatpickr.min.css",
                "core/vendor/flatpickr/plugins/monthSelect/style.css",
                "core/css/flatpickr_unfold.css",
            ],
        }

        js = [
            "core/vendor/flatpickr/flatpickr.min.js",
            "core/vendor/flatpickr/l10n/vn.js",
            "core/vendor/flatpickr/plugins/monthSelect/index.js",
            "core/js/flatpickr_init.js",
            "core/js/flatpickr_utils.js",
        ]
