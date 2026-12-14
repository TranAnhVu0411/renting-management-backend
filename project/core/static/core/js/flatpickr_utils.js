(function (window) {
    "use strict";

    function getInstance(wrapper) {
        return wrapper?._flatpickr || null;
    }

    /**
     * Refresh disabled states of Month Select Plugin.
     */
    function refreshMonthSelect(fp) {
        if (!fp?.rContainer) return;

        const months = fp.rContainer.querySelectorAll(
            ".flatpickr-monthSelect-month"
        );

        months.forEach((month, index) => {
            const monthDate = new Date(
                fp.currentYear,
                index,
                1
            );

            const isEnabled = fp.isEnabled(monthDate, true);

            // Support different monthSelectPlugin versions.
            month.classList.toggle(
                "flatpickr-disabled",
                !isEnabled
            );

            month.classList.toggle(
                "disabled",
                !isEnabled
            );

            month.setAttribute(
                "aria-disabled",
                String(!isEnabled)
            );
        });
    }

    function setMinDate(wrapper, date) {
        const fp = getInstance(wrapper);

        if (!fp) return false;

        fp.set("minDate", date);
        fp.redraw();

        refreshMonthSelect(fp);

        return true;
    }

    function setMaxDate(wrapper, date) {
        const fp = getInstance(wrapper);

        if (!fp) return false;

        fp.set("maxDate", date);
        fp.redraw();

        refreshMonthSelect(fp);

        return true;
    }

    function clear(wrapper) {
        const fp = getInstance(wrapper);

        if (!fp) return false;

        fp.clear();

        // Notify Alpine.js that the original input value changed.
        fp.input.dispatchEvent(
            new Event("input", {
                bubbles: true,
            })
        );

        return true;
    }

    function getSelectedDate(wrapper) {
        const fp = getInstance(wrapper);

        return fp?.selectedDates[0] || null;
    }

    function setDate(wrapper, date) {
        const fp = getInstance(wrapper);

        if (!fp) return false;

        if (!date) {
            fp.clear();
            return true;
        }

        fp.setDate(date, true);

        return true;
    }

    window.FlatpickrUtils = Object.freeze({
        getInstance,
        setMinDate,
        setMaxDate,
        clear,
        getSelectedDate,
        setDate,
    });

})(window);