/** @odoo-module **/

import { registry } from "@web/core/registry";
import { jsonrpc } from "@web/core/network/rpc_service";

const CUSTOM_STYLE_ID = "nexa-ui-custom-style";

function setCssVar(name, value) {
    if (value !== undefined && value !== null) {
        document.documentElement.style.setProperty(name, value);
    }
}

function removeDensityClasses() {
    document.documentElement.classList.remove(
        "nexa-density-compact",
        "nexa-density-comfortable",
        "nexa-density-spacious"
    );
    if (document.body) {
        document.body.classList.remove(
            "nexa-density-compact",
            "nexa-density-comfortable",
            "nexa-density-spacious"
        );
    }
}

function ensureCustomStyleNode() {
    let styleNode = document.getElementById(CUSTOM_STYLE_ID);
    if (!styleNode) {
        styleNode = document.createElement("style");
        styleNode.id = CUSTOM_STYLE_ID;
        document.head.appendChild(styleNode);
    }
    return styleNode;
}

function applyCustomCss(cssText) {
    const styleNode = ensureCustomStyleNode();
    styleNode.textContent = cssText || "";
}

function clearThemeState() {
    document.documentElement.classList.remove("nexa-ui-enabled");
    document.documentElement.removeAttribute("data-nexa-theme-code");
    document.documentElement.removeAttribute("data-nexa-theme-mode");
    removeDensityClasses();
    if (document.body) {
        document.body.classList.remove("nexa-ui-enabled");
    }
    applyCustomCss("");
}

function applyTheme(themePayload) {
    const theme = themePayload.theme || {};
    const tokens = theme.tokens || {};

    document.documentElement.classList.add("nexa-ui-enabled");
    document.documentElement.setAttribute("data-nexa-theme-code", theme.code || "");
    document.documentElement.setAttribute("data-nexa-theme-mode", theme.mode || "light");

    if (document.body) {
        document.body.classList.add("nexa-ui-enabled");
    }

    removeDensityClasses();
    const densityClass = `nexa-density-${theme.density || "comfortable"}`;
    document.documentElement.classList.add(densityClass);
    if (document.body) {
        document.body.classList.add(densityClass);
    }

    setCssVar("--nexa-primary", tokens.primary || "#5B3EFF");
    setCssVar("--nexa-secondary", tokens.secondary || "#00B894");
    setCssVar("--nexa-navbar-bg", tokens.navbar_bg || "#1F2937");
    setCssVar("--nexa-sidebar-bg", tokens.sidebar_bg || "#111827");
    setCssVar("--nexa-sidebar-hover-bg", tokens.sidebar_hover_bg || "#1E293B");
    setCssVar("--nexa-text", tokens.text || "#F9FAFB");
    setCssVar("--nexa-text-muted", tokens.text_muted || "#CBD5E1");
    setCssVar("--nexa-link", tokens.link || "#60A5FA");
    setCssVar("--nexa-border", tokens.border || "#D9E1EC");
    setCssVar("--nexa-content-bg", tokens.content_bg || "#F8FAFC");
    setCssVar("--nexa-card-bg", tokens.card_bg || "#FFFFFF");
    setCssVar("--nexa-success", tokens.success || "#16A34A");
    setCssVar("--nexa-warning", tokens.warning || "#D97706");
    setCssVar("--nexa-danger", tokens.danger || "#DC2626");
    setCssVar("--nexa-info", tokens.info || "#2563EB");
    setCssVar("--nexa-button-hover", tokens.button_hover || "#4C2EDB");

    setCssVar("--nexa-radius-sm", tokens.radius_sm || "8px");
    setCssVar("--nexa-radius-md", tokens.radius_md || "12px");
    setCssVar("--nexa-radius-lg", tokens.radius_lg || "16px");

    setCssVar("--nexa-shadow-sm", tokens.shadow_sm || "0 2px 8px rgba(15, 23, 42, 0.06)");
    setCssVar("--nexa-shadow-md", tokens.shadow_md || "0 8px 22px rgba(15, 23, 42, 0.12)");
    setCssVar("--nexa-shadow-lg", tokens.shadow_lg || "0 12px 28px rgba(15, 23, 42, 0.16)");

    // Odoo core variables
    setCssVar("--o-brand-primary", tokens.primary || "#5B3EFF");
    setCssVar("--o-brand-odoo", tokens.primary || "#5B3EFF");
    setCssVar("--o-navbar-background", tokens.navbar_bg || "#1F2937");
    setCssVar("--o-navbar-entry-color", tokens.text || "#F9FAFB");
    setCssVar("--o-navbar-entry-background-hover", "rgba(255, 255, 255, 0.08)");
    setCssVar("--o-navbar-entry-background-active", "rgba(255, 255, 255, 0.12)");

    applyCustomCss(tokens.custom_css || "");
}

async function loadTheme() {
    try {
        const result = await jsonrpc("/nexa_ui_studio/theme/current", {});
        if (!result || !result.enabled) {
            clearThemeState();
            return;
        }
        applyTheme(result);
    } catch (error) {
        console.error("Nexa UI Studio: failed to load theme", error);
        clearThemeState();
    }
}

registry.category("services").add("nexa_ui_theme_loader", {
    start() {
        loadTheme();
        return {};
    },
});