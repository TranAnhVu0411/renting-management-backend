(function () {
    "use strict";

    const TENANCY_SELECTOR = "#id_tenancy";
    const BILLING_MONTH_SELECTOR = "#id_billing_month";

    function getElements() {
        const tenancyInput = document.querySelector(TENANCY_SELECTOR);
        const billingMonthInput = document.querySelector(
            BILLING_MONTH_SELECTOR
        );

        if (!tenancyInput || !billingMonthInput) {
            return null;
        }

        const monthWrapper = billingMonthInput.closest(
            "[data-flatpickr-wrapper]"
        );

        if (!monthWrapper) {
            return null;
        }

        return {
            tenancyInput,
            billingMonthInput,
            monthWrapper,
        };
    }

    function parseISODate(value) {
        if (!value) return null;

        const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);

        if (!match) return null;

        const year = Number(match[1]);
        const month = Number(match[2]);
        const day = Number(match[3]);

        const date = new Date(year, month - 1, day);

        // Tránh chấp nhận ngày không hợp lệ như 2026-13-40.
        if (
            date.getFullYear() !== year ||
            date.getMonth() !== month - 1 ||
            date.getDate() !== day
        ) {
            return null;
        }

        return date;
    }

    function getFirstDayOfMonth(date) {
        return new Date(
            date.getFullYear(),
            date.getMonth(),
            1
        );
    }

    function updateMinMonth(monthWrapper, billingStartDate) {
        const startDate = parseISODate(billingStartDate);

        const minDate = startDate
            ? getFirstDayOfMonth(startDate)
            : null;

        const fp = FlatpickrUtils.getInstance(monthWrapper);

        if (!fp) return;

        const selectedDate = FlatpickrUtils.getSelectedDate(
            monthWrapper
        );

        if (
            selectedDate &&
            minDate &&
            getFirstDayOfMonth(selectedDate) < minDate
        ) {
            FlatpickrUtils.clear(monthWrapper);
        }

        FlatpickrUtils.setMinDate(monthWrapper, minDate);
    }

    function initializeTenancyBillingForm() {
        const elements = getElements();

        if (!elements) return;

        const {
            tenancyInput,
            billingMonthInput,
            monthWrapper,
        } = elements;

        const urlTemplate = billingMonthInput.dataset
            .tenancyBillingStartDateUrl;

        if (!urlTemplate) {
            console.error(
                "Missing billing start date API URL."
            );
            return;
        }

        let requestSequence = 0;

        async function handleTenancyChange() {
            const sequence = ++requestSequence;
            const tenancyId = tenancyInput.value;

            if (!tenancyId) {
                updateMinMonth(monthWrapper, null);
                return;
            }

            const url = urlTemplate.replace(
                "00000000-0000-0000-0000-000000000000",
                encodeURIComponent(tenancyId)
            );

            try {
                const response = await fetch(url, {
                    headers: {
                        "X-Requested-With": "XMLHttpRequest",
                    },
                });

                if (!response.ok) {
                    throw new Error(
                        `API request failed: ${response.status}`
                    );
                }

                const data = await response.json();

                // Bỏ qua response cũ nếu người dùng đã chọn
                // một Tenancy khác trong lúc API đang xử lý.
                if (sequence !== requestSequence) return;

                if (tenancyInput.value !== tenancyId) return;

                updateMinMonth(
                    monthWrapper,
                    data.billing_start_date
                );

            } catch (error) {
                if (sequence !== requestSequence) return;

                console.error(
                    "Unable to update billing month limit:",
                    error
                );
            }
        }

        tenancyInput.addEventListener(
            "change",
            handleTenancyChange
        );

        // Xử lý cả trường hợp edit form đã có Tenancy.
        handleTenancyChange();
    }

    function start() {
        if (!window.FlatpickrUtils) {
            console.error("FlatpickrUtils has not been loaded.");
            return;
        }

        initializeTenancyBillingForm();
    }

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded",
            start
        );
    } else {
        start();
    }
})();