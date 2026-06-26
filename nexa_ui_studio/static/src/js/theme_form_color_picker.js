/** @odoo-module **/

const COLOR_FIELDS = [
    "token_primary",
    "token_secondary",
    "token_button_hover",
    "token_link",
    "token_navbar_bg",
    "token_sidebar_bg",
    "token_sidebar_hover_bg",
    "token_content_bg",
    "token_card_bg",
    "token_border",
    "token_text",
    "token_text_muted",
    "token_success",
    "token_warning",
    "token_danger",
    "token_info",
];

function isHexColor(value) {
    return /^#([0-9A-Fa-f]{6})$/.test((value || "").trim());
}

function normalizeHex(value, fallback = "#5B3EFF") {
    const v = (value || "").trim();
    return isHexColor(v) ? v.toUpperCase() : fallback;
}

function findInput(fieldName) {
    return document.querySelector(
        `.o_form_view .o_field_widget[name="${fieldName}"] input, .o_form_view input[name="${fieldName}"]`
    );
}

function enhanceColorInput(input) {
    if (!input || input.dataset.nexaColorEnhanced === "1") {
        return;
    }

    input.dataset.nexaColorEnhanced = "1";

    const currentValue = normalizeHex(input.value, "#5B3EFF");

    const wrapper = document.createElement("div");
    wrapper.className = "nexa_color_picker_wrap";

    const picker = document.createElement("input");
    picker.type = "color";
    picker.className = "nexa_color_picker";
    picker.value = currentValue;

    const valueBox = document.createElement("span");
    valueBox.className = "nexa_color_value";
    valueBox.textContent = currentValue;

    input.style.display = "none";

    picker.addEventListener("input", () => {
        const newValue = picker.value.toUpperCase();
        input.value = newValue;
        valueBox.textContent = newValue;
        input.dispatchEvent(new Event("input", { bubbles: true }));
        input.dispatchEvent(new Event("change", { bubbles: true }));
    });

    input.insertAdjacentElement("afterend", wrapper);
    wrapper.appendChild(picker);
    wrapper.appendChild(valueBox);
}

function initColorPickers() {
    let found = 0;
    for (const fieldName of COLOR_FIELDS) {
        const input = findInput(fieldName);
        if (input) {
            found += 1;
            enhanceColorInput(input);
        }
    }
    return found > 0;
}

function bootColorPickers() {
    let tries = 0;
    const maxTries = 20;

    const timer = setInterval(() => {
        tries += 1;
        const done = initColorPickers();
        if (done || tries >= maxTries) {
            clearInterval(timer);
        }
    }, 400);
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bootColorPickers);
} else {
    bootColorPickers();
}