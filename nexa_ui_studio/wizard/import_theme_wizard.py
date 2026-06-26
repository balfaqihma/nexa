from odoo import fields, models, _
from odoo.exceptions import ValidationError
import json
import re


HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


class NexaUiThemeImportWizard(models.TransientModel):
    _name = "nexa.ui.theme.import.wizard"
    _description = "Nexa UI Theme Import Wizard"

    json_text = fields.Text(required=True, string="Theme JSON")
    apply_to_current_company = fields.Boolean(string="Apply to Current Company After Import")

    def _validate_hex(self, field_name, value):
        if not HEX_COLOR_RE.fullmatch(value or ""):
            raise ValidationError(_("Invalid HEX color in '%s'.") % field_name)

    def _validate_payload(self, payload):
        required_top = ["name", "code", "category", "mode", "density", "tokens", "layout"]
        for key in required_top:
            if key not in payload:
                raise ValidationError(_("Missing required key: %s") % key)

        if payload["category"] not in {"corporate", "dark", "minimal", "vivid", "soft"}:
            raise ValidationError(_("Invalid category value."))

        if payload["mode"] not in {"light", "dark"}:
            raise ValidationError(_("Invalid mode value."))

        if payload["density"] not in {"compact", "comfortable", "spacious"}:
            raise ValidationError(_("Invalid density value."))

        required_tokens = [
            "token_primary",
            "token_secondary",
            "token_navbar_bg",
            "token_sidebar_bg",
            "token_sidebar_hover_bg",
            "token_text",
            "token_text_muted",
            "token_link",
            "token_border",
            "token_content_bg",
            "token_card_bg",
            "token_success",
            "token_warning",
            "token_danger",
            "token_info",
            "token_button_hover",
        ]
        for token_key in required_tokens:
            if token_key not in payload["tokens"]:
                raise ValidationError(_("Missing required token: %s") % token_key)
            self._validate_hex(token_key, payload["tokens"][token_key])

        required_layout = ["radius_sm", "radius_md", "radius_lg", "shadow_sm", "shadow_md", "shadow_lg"]
        for layout_key in required_layout:
            if layout_key not in payload["layout"]:
                raise ValidationError(_("Missing required layout key: %s") % layout_key)

    def action_import_theme(self):
        self.ensure_one()

        try:
            payload = json.loads(self.json_text or "{}")
        except json.JSONDecodeError:
            raise ValidationError(_("Invalid JSON content."))

        self._validate_payload(payload)

        name = payload["name"]
        code = payload["code"]
        category = payload["category"]
        mode = payload["mode"]
        density = payload["density"]
        tokens = payload["tokens"]
        layout = payload["layout"]
        meta = payload.get("meta", {})

        theme_model = self.env["nexa.ui.theme"]
        unique_code = theme_model._get_unique_code(code)

        version_display = meta.get("theme_version", "1.0.0")
        parts = version_display.split(".")
        try:
            major = int(parts[0]) if len(parts) > 0 else 1
            minor = int(parts[1]) if len(parts) > 1 else 0
            patch = int(parts[2]) if len(parts) > 2 else 0
        except ValueError:
            major, minor, patch = 1, 0, 0

        new_theme = theme_model.create({
            "name": name,
            "code": unique_code,
            "active": payload.get("active", True),
            "is_system": False,
            "category": category,
            "mode": mode,
            "density": density,
            "version_major": major,
            "version_minor": minor,
            "version_patch": patch,
            "schema_version": meta.get("schema_version", "1.0"),
            "token_primary": tokens["token_primary"],
            "token_secondary": tokens["token_secondary"],
            "token_navbar_bg": tokens["token_navbar_bg"],
            "token_sidebar_bg": tokens["token_sidebar_bg"],
            "token_sidebar_hover_bg": tokens["token_sidebar_hover_bg"],
            "token_text": tokens["token_text"],
            "token_text_muted": tokens["token_text_muted"],
            "token_link": tokens["token_link"],
            "token_border": tokens["token_border"],
            "token_content_bg": tokens["token_content_bg"],
            "token_card_bg": tokens["token_card_bg"],
            "token_success": tokens["token_success"],
            "token_warning": tokens["token_warning"],
            "token_danger": tokens["token_danger"],
            "token_info": tokens["token_info"],
            "token_button_hover": tokens["token_button_hover"],
            "radius_sm": layout["radius_sm"],
            "radius_md": layout["radius_md"],
            "radius_lg": layout["radius_lg"],
            "shadow_sm": layout["shadow_sm"],
            "shadow_md": layout["shadow_md"],
            "shadow_lg": layout["shadow_lg"],
            "custom_css": payload.get("custom_css", ""),
            "notes": payload.get("notes", ""),
            "release_notes": payload.get("release_notes", ""),
        })

        if self.apply_to_current_company:
            self.env.company.sudo().write({"ui_theme_id": new_theme.id})

        return {
            "type": "ir.actions.act_window",
            "name": _("Imported Theme"),
            "res_model": "nexa.ui.theme",
            "res_id": new_theme.id,
            "view_mode": "form",
            "target": "current",
        }