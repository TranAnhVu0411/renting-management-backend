(function () {
    "use strict";

    const TENANCY_SELECTOR = "#id_tenancy";
    const BILLING_MONTH_SELECTOR = "#id_billing_month";
    const BILLING_START_DATE_SELECTOR = "#id_billing_start_date";
    const BILLING_END_DATE_SELECTOR = "#id_billing_end_date";

    // Get all required elements and their wrappers. Return null if any of them is missing.
    function getElements() {
        const tenancyInput = document.querySelector(TENANCY_SELECTOR);
        const billingMonthInput = document.querySelector(
            BILLING_MONTH_SELECTOR
        );
        const billingStartDateInput = document.querySelector(
            BILLING_START_DATE_SELECTOR
        );
        const billingEndDateInput = document.querySelector(
            BILLING_END_DATE_SELECTOR
        );

        if (!tenancyInput || !billingMonthInput || !billingStartDateInput || !billingEndDateInput) {
            return null;
        }

        const monthWrapper = billingMonthInput.closest(
            "[data-flatpickr-wrapper]"
        );
        const billingStartDateWrapper = billingStartDateInput.closest(
            "[data-flatpickr-wrapper]"
        );
        const billingEndDateWrapper = billingEndDateInput.closest(
            "[data-flatpickr-wrapper]"
        );

        if (!monthWrapper || !billingStartDateWrapper || !billingEndDateWrapper) {
            return null;
        }

        return {
            tenancyInput,
            billingMonthInput,
            monthWrapper,
            billingStartDateInput,
            billingStartDateWrapper,
            billingEndDateInput,
            billingEndDateWrapper,
        };
    }

    // Util functions
    function parseISODate(value) {
        if (!value) return null;

        const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);

        if (!match) return null;

        const year = Number(match[1]);
        const month = Number(match[2]);
        const day = Number(match[3]);

        const date = new Date(year, month - 1, day);

        if (
            date.getFullYear() !== year ||
            date.getMonth() !== month - 1 ||
            date.getDate() !== day
        ) {
            return null;
        }

        return date;
    }

    function formatISODate(date) {
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, "0");
        const day = String(date.getDate()).padStart(2, "0");

        return `${year}-${month}-${day}`;
    }

    function isSameMonth(date1, date2) {
        return (
            date1 &&
            date2 &&
            date1.getFullYear() === date2.getFullYear() &&
            date1.getMonth() === date2.getMonth()
        );
    }

    function getLastDayOfMonth(date) {
        return new Date(
            date.getFullYear(),
            date.getMonth() + 1,
            0
        );
    }

    function getFirstDayOfMonth(date) {
        return new Date(
            date.getFullYear(),
            date.getMonth(),
            1
        );
    }

    function calculateBillingDates(billingMonth, tenancyData) {
        const month = parseISODate(billingMonth);

        if (!month || !tenancyData) {
            return null;
        }

        const tenancyStart = parseISODate(
            tenancyData.billing_start_date
        );

        const contractEnd = parseISODate(
            tenancyData.contract_end_date
        );

        const startDate = (
            tenancyStart && isSameMonth(tenancyStart, month)
        )
            ? tenancyStart
            : getFirstDayOfMonth(month);

        const endDate = (
            contractEnd && isSameMonth(contractEnd, month)
        )
            ? contractEnd
            : getLastDayOfMonth(month);

        return {
            billing_start_date: formatISODate(startDate),
            billing_end_date: formatISODate(endDate),
        };
    }

    // Update the minimum date for the month picker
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

    // Update the billing start and end dates based on the selected month and tenancy data
    function updateBillingDates(billingStartDateWrapper, billingEndDateWrapper, monthWrapper, tenancyData) {
        const monthDate = FlatpickrUtils.getSelectedDate(
            monthWrapper
        );

        if (!monthDate || !tenancyData) {
            FlatpickrUtils.clear(billingStartDateWrapper);
            FlatpickrUtils.clear(billingEndDateWrapper);
            return;
        }

        const billingMonth = formatISODate(
            getFirstDayOfMonth(monthDate)
        );

        const dates = calculateBillingDates(
            billingMonth,
            tenancyData
        );

        if (!dates) return;

        FlatpickrUtils.setDate(
            billingStartDateWrapper,
            dates.billing_start_date
        );

        FlatpickrUtils.setDate(
            billingEndDateWrapper,
            dates.billing_end_date
        );
    }

    function synchronizeBillingDateLimits(
        billingStartDateWrapper,
        billingEndDateWrapper
    ) {
        const startDate = FlatpickrUtils.getSelectedDate(
            billingStartDateWrapper
        );

        const endDate = FlatpickrUtils.getSelectedDate(
            billingEndDateWrapper
        );

        // billing_start_date không được lớn hơn billing_end_date.
        FlatpickrUtils.setMaxDate(
            billingStartDateWrapper,
            endDate
        );

        // billing_end_date không được nhỏ hơn billing_start_date.
        FlatpickrUtils.setMinDate(
            billingEndDateWrapper,
            startDate
        );
    }

    // Initialize the tenancy billing form and set up event listeners
    function initializeTenancyBillingForm() {
        const elements = getElements();

        if (!elements) return;

        const {
            tenancyInput,
            billingMonthInput,
            monthWrapper,
            billingStartDateInput,
            billingStartDateWrapper,
            billingEndDateInput,
            billingEndDateWrapper,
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
        let tenancyData = null;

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

                tenancyData = data;
                updateMinMonth(
                    monthWrapper,
                    data.billing_start_date
                );
                updateBillingDates(billingStartDateWrapper, billingEndDateWrapper, monthWrapper, data);
                synchronizeBillingDateLimits(
                    billingStartDateWrapper,
                    billingEndDateWrapper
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

        billingMonthInput.addEventListener(
            "change",
            () => {
                updateBillingDates(billingStartDateWrapper, billingEndDateWrapper, monthWrapper, tenancyData);
            }
        );

        billingStartDateInput.addEventListener(
            "change",
            () => {
                synchronizeBillingDateLimits(
                    billingStartDateWrapper,
                    billingEndDateWrapper
                );
            }
        );

        billingEndDateInput.addEventListener(
            "change",
            () => {
                synchronizeBillingDateLimits(
                    billingStartDateWrapper,
                    billingEndDateWrapper
                );
            }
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