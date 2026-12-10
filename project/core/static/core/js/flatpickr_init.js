
(function () {
    "use strict";

    const SELECTOR = '[data-flatpickr="date"]';

    function getLanguageConfig() {
        const language = (
            document.documentElement.lang || "vi"
        ).toLowerCase();

        if (language.startsWith("vi")) {
            return {
                locale: flatpickr.l10ns.vn,
                altFormat: "d/m/Y",
            };
        }

        return {
            locale: flatpickr.l10ns.default,
            altFormat: "Y-m-d",
        };
    }

    function initializeDatePicker(input) {
        if (input._flatpickr) return;

        const languageConfig = getLanguageConfig();

        const fp = flatpickr(input, {
            dateFormat: "Y-m-d",
            altInput: true,
            altFormat: languageConfig.altFormat,
            altInputClass: input.className,
            allowInput: false,
            disableMobile: true,
            locale: languageConfig.locale,
        });
        bindClearShortcut(fp);
    }

    function bindClearShortcut(fp) {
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

        if (root.matches?.(SELECTOR)) {
            initializeDatePicker(root);
        }

        root.querySelectorAll?.(SELECTOR).forEach(
            initializeDatePicker
        );
    }

    function observeDynamicElements() {
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType !== Node.ELEMENT_NODE) {
                        return;
                    }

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
