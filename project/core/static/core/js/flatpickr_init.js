(function () {
    "use strict";

    const SELECTOR = "[data-flatpickr-wrapper]";

    function getLanguageConfig(type) {
        const language = (
            document.documentElement.lang || "vi"
        ).toLowerCase();

        if (language.startsWith("vi")) {
            return {
                locale: flatpickr.l10ns.vn,
                altFormat: type === "month" ? "m/Y" : "d/m/Y",
            };
        }

        return {
            locale: flatpickr.l10ns.default,
            altFormat: type === "month" ? "Y-m" : "Y-m-d",
        };
    }

    function initializeDatePicker(wrapper) {
        if (wrapper._flatpickr) return;

        const input = wrapper.querySelector("[data-input]");

        if (!input) return;

        const languageConfig = getLanguageConfig("date");

        const fp = flatpickr(wrapper, {
            wrap: true,
            dateFormat: "Y-m-d",
            altInput: true,
            altFormat: languageConfig.altFormat,
            altInputClass: input.className,
            allowInput: false,
            disableMobile: true,
            locale: languageConfig.locale,
        });

        // Support Backspace/Delete.
        enableKeyboardClear(fp);
    }

    function initializeMonthPicker(wrapper) {
        if (wrapper._flatpickr) return;

        if (typeof monthSelectPlugin === "undefined") {
            console.error("Flatpickr monthSelectPlugin has not been loaded.");
            return;
        }

        const input = wrapper.querySelector("[data-input]");

        if (!input) return;

        const languageConfig = getLanguageConfig("month");

        const fp = flatpickr(wrapper, {
            wrap: true,

            dateFormat: "Y-m-d",
            altInput: true,
            altFormat: languageConfig.altFormat,
            altInputClass: input.className,

            allowInput: false,
            disableMobile: true,
            locale: languageConfig.locale,

            plugins: [
                new monthSelectPlugin({
                    shorthand: false,
                    dateFormat: "Y-m-d",
                    altFormat: languageConfig.altFormat,
                }),
            ],
        });

        // Support Backspace/Delete.
        enableKeyboardClear(fp);
    }

    function enableKeyboardClear(fp) {
        if (!fp.altInput) return;

        fp.altInput.addEventListener("keydown", (event) => {
            if (
                event.key === "Backspace" ||
                event.key === "Delete"
            ) {
                event.preventDefault();
                fp.clear();
            }
        });
    }

    function initialize(root = document) {
        if (typeof flatpickr === "undefined") {
            console.error("Flatpickr has not been loaded.");
            return;
        }

        const initializeWrapper = (wrapper) => {
            const type = wrapper.dataset.flatpickrType;

            if (type === "date") {
                initializeDatePicker(wrapper);
            } else if (type === "month") {
                initializeMonthPicker(wrapper);
            }
        };

        if (root.matches?.(SELECTOR)) {
            initializeWrapper(root);
        }

        root.querySelectorAll?.(SELECTOR).forEach(
            initializeWrapper
        );
    }

    function observeDynamicElements() {
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType !== Node.ELEMENT_NODE) return;

                    initialize(node);
                });
            });
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true,
        });
    }

    function start() {
        initialize();
        observeDynamicElements();
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", start);
    } else {
        start();
    }
})();
