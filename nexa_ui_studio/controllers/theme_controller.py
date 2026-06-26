from odoo import http, fields
from odoo.http import request
import json


class NexaUiStudioController(http.Controller):

    def _get_runtime_theme(self):
        env = request.env
        icp = env["ir.config_parameter"].sudo()

        enabled = icp.get_param("nexa_ui_studio.enabled", "True") == "True"
        if not enabled:
            return False

        allow_company_override = icp.get_param("nexa_ui_studio.allow_company_override", "True") == "True"
        default_theme_id = int(icp.get_param("nexa_ui_studio.default_theme_id", "0") or 0)

        theme = False
        if allow_company_override and env.company.ui_theme_id:
            theme = env.company.ui_theme_id

        if not theme and default_theme_id:
            theme = env["nexa.ui.theme"].sudo().browse(default_theme_id)
            if not theme.exists():
                theme = False

        if not theme:
            theme = env["nexa.ui.theme"].sudo().search(
                [("code", "=", "nexa_default"), ("active", "=", True)],
                limit=1,
            )

        if not theme:
            theme = env["nexa.ui.theme"].sudo().search([("active", "=", True)], limit=1)

        return theme

    @http.route("/nexa_ui_studio/theme/current", type="json", auth="user", csrf=False)
    def get_current_theme(self):
        theme = self._get_runtime_theme()

        if not theme:
            return {
                "enabled": False,
                "theme": {},
            }

        return {
            "enabled": True,
            "theme": {
                "id": theme.id,
                "name": theme.name,
                "code": theme.code,
                "mode": theme.mode,
                "density": theme.density,
                "tokens": {
                    "primary": theme.token_primary,
                    "secondary": theme.token_secondary,
                    "navbar_bg": theme.token_navbar_bg,
                    "sidebar_bg": theme.token_sidebar_bg,
                    "sidebar_hover_bg": theme.token_sidebar_hover_bg,
                    "text": theme.token_text,
                    "text_muted": theme.token_text_muted,
                    "link": theme.token_link,
                    "border": theme.token_border,
                    "content_bg": theme.token_content_bg,
                    "card_bg": theme.token_card_bg,
                    "success": theme.token_success,
                    "warning": theme.token_warning,
                    "danger": theme.token_danger,
                    "info": theme.token_info,
                    "button_hover": theme.token_button_hover,
                    "radius_sm": f"{theme.radius_sm}px",
                    "radius_md": f"{theme.radius_md}px",
                    "radius_lg": f"{theme.radius_lg}px",
                    "shadow_sm": theme.shadow_sm,
                    "shadow_md": theme.shadow_md,
                    "shadow_lg": theme.shadow_lg,
                    "custom_css": theme.custom_css or "",
                },
            },
        }

    @http.route("/nexa_ui_studio/theme/export/<int:theme_id>", type="http", auth="user")
    def export_theme(self, theme_id, **kwargs):
        theme = request.env["nexa.ui.theme"].sudo().browse(theme_id)
        if not theme.exists():
            return request.not_found()

        theme.write({
            "export_count": theme.export_count + 1,
            "exported_at": fields.Datetime.now(),
        })

        payload = theme._export_payload()
        filename = f"{theme.code}_v{theme.version_display}.json"
        body = json.dumps(payload, indent=2, ensure_ascii=False)

        headers = [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Disposition", f'attachment; filename="{filename}"'),
        ]
        return request.make_response(body, headers=headers)