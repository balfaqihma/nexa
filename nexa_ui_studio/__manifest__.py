{
    "name": "Nexa UI Studio",
    "version": "17.0.1.0.0",
    "summary": "Professional UI and theme studio for Odoo backend",
    "description": """
Nexa UI Studio
================
A professional UI customization framework for Odoo backend.

Main features:
- Theme library
- Company-based themes
- Design tokens
- Extendable UI styling architecture
    """,
    "category": "Tools",
    "author": "Nexa",
    "license": "LGPL-3",
    "depends": ["base", "web"],
    "data": [
        "security/ir.model.access.csv",
        "views/ui_theme_views.xml",
        "views/res_company_views.xml",
        "views/res_config_settings_views.xml",
        "views/import_theme_wizard_views.xml",
        "views/menus.xml",
        "data/ui_theme_data.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "nexa_ui_studio/static/src/scss/tokens.scss",
            "nexa_ui_studio/static/src/scss/components/navbar.scss",
            "nexa_ui_studio/static/src/scss/components/buttons.scss",
            "nexa_ui_studio/static/src/scss/components/search.scss",
            "nexa_ui_studio/static/src/scss/components/dropdown.scss",
            "nexa_ui_studio/static/src/scss/components/forms.scss",
            "nexa_ui_studio/static/src/scss/components/statusbar.scss",
            "nexa_ui_studio/static/src/scss/components/smart_buttons.scss",
            "nexa_ui_studio/static/src/scss/components/popovers.scss",
            "nexa_ui_studio/static/src/scss/components/mail_systray.scss",
            "nexa_ui_studio/static/src/scss/theme_form.scss",
            "nexa_ui_studio/static/src/scss/theme_library.scss",
            "nexa_ui_studio/static/src/scss/ui_studio.scss",
            "nexa_ui_studio/static/src/js/theme_loader.js",
            "nexa_ui_studio/static/src/js/theme_form_color_picker.js",
        ],
    },
    "installable": True,
    "application": True,
}