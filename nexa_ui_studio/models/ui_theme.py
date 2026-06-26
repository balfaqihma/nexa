from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import re


HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


def _hex_to_rgb(value):
    value = (value or "").strip().lstrip("#")
    if len(value) != 6:
        return (0, 0, 0)
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _relative_luminance(rgb):
    def channel(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def _contrast_ratio(hex_a, hex_b):
    lum_a = _relative_luminance(_hex_to_rgb(hex_a))
    lum_b = _relative_luminance(_hex_to_rgb(hex_b))
    lighter = max(lum_a, lum_b)
    darker = min(lum_a, lum_b)
    return (lighter + 0.05) / (darker + 0.05)


class NexaUiTheme(models.Model):
    _name = "nexa.ui.theme"
    _description = "Nexa UI Theme"
    _order = "name"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    active = fields.Boolean(default=True)
    is_system = fields.Boolean(
        string="System Theme",
        help="System themes are delivered by the module and should not be deleted.",
    )
    notes = fields.Text()

    category = fields.Selection(
        selection=[
            ("corporate", "Corporate"),
            ("dark", "Dark"),
            ("minimal", "Minimal"),
            ("vivid", "Vivid"),
            ("soft", "Soft"),
        ],
        default="corporate",
        required=True,
    )

    mode = fields.Selection(
        selection=[
            ("light", "Light"),
            ("dark", "Dark"),
        ],
        default="light",
        required=True,
    )

    density = fields.Selection(
        selection=[
            ("compact", "Compact"),
            ("comfortable", "Comfortable"),
            ("spacious", "Spacious"),
        ],
        default="comfortable",
        required=True,
    )

    source_theme_id = fields.Many2one(
        "nexa.ui.theme",
        string="Source Theme",
        readonly=True,
        ondelete="set null",
        help="If this theme was duplicated from another theme, this field tracks the original source theme.",
    )

    company_ids = fields.One2many(
        "res.company",
        "ui_theme_id",
        string="Companies",
    )
    company_count = fields.Integer(compute="_compute_company_count", string="Companies Count")

    is_global_default = fields.Boolean(
        compute="_compute_theme_flags",
        string="Is Global Default",
    )
    is_current_company_theme = fields.Boolean(
        compute="_compute_theme_flags",
        string="Is Current Company Theme",
    )

    version_major = fields.Integer(default=1, required=True)
    version_minor = fields.Integer(default=0, required=True)
    version_patch = fields.Integer(default=0, required=True)
    version_display = fields.Char(compute="_compute_version_display", string="Version")
    schema_version = fields.Char(default="1.0", required=True)
    export_count = fields.Integer(default=0, readonly=True)
    exported_at = fields.Datetime(readonly=True)
    release_notes = fields.Text()

    preview_html = fields.Html(
        string="Preview",
        compute="_compute_preview_html",
        sanitize=False,
    )

    contrast_navbar = fields.Float(
        string="Navbar Contrast",
        compute="_compute_contrast_metrics",
        digits=(16, 2),
    )
    contrast_surface = fields.Float(
        string="Surface Contrast",
        compute="_compute_contrast_metrics",
        digits=(16, 2),
    )
    contrast_status = fields.Selection(
        selection=[
            ("good", "Good"),
            ("fair", "Fair"),
            ("poor", "Poor"),
        ],
        string="Contrast Status",
        compute="_compute_contrast_metrics",
    )
    quality_recommendation = fields.Char(
        compute="_compute_contrast_metrics",
        string="Quality Recommendation",
    )

    # Core color tokens
    token_primary = fields.Char(default="#5B3EFF", required=True)
    token_secondary = fields.Char(default="#00B894", required=True)
    token_navbar_bg = fields.Char(default="#1F2937", required=True)
    token_sidebar_bg = fields.Char(default="#111827", required=True)
    token_sidebar_hover_bg = fields.Char(default="#1E293B", required=True)

    token_text = fields.Char(default="#F9FAFB", required=True)
    token_text_muted = fields.Char(default="#CBD5E1", required=True)
    token_link = fields.Char(default="#60A5FA", required=True)

    token_border = fields.Char(default="#D9E1EC", required=True)
    token_content_bg = fields.Char(default="#F8FAFC", required=True)
    token_card_bg = fields.Char(default="#FFFFFF", required=True)

    token_success = fields.Char(default="#16A34A", required=True)
    token_warning = fields.Char(default="#D97706", required=True)
    token_danger = fields.Char(default="#DC2626", required=True)
    token_info = fields.Char(default="#2563EB", required=True)

    token_button_hover = fields.Char(default="#4C2EDB", required=True)

    # Radius tokens
    radius_sm = fields.Integer(default=8, required=True)
    radius_md = fields.Integer(default=12, required=True)
    radius_lg = fields.Integer(default=16, required=True)

    # Shadow tokens
    shadow_sm = fields.Char(default="0 2px 8px rgba(15, 23, 42, 0.06)", required=True)
    shadow_md = fields.Char(default="0 8px 22px rgba(15, 23, 42, 0.12)", required=True)
    shadow_lg = fields.Char(default="0 12px 28px rgba(15, 23, 42, 0.16)", required=True)

    custom_css = fields.Text(
        help="Optional advanced CSS overrides for this theme."
    )

    _sql_constraints = [
        ("nexa_ui_theme_code_uniq", "unique(code)", "Theme code must be unique."),
    ]

    def _token_field_names(self):
        return [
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

    def _layout_field_names(self):
        return [
            "radius_sm",
            "radius_md",
            "radius_lg",
            "shadow_sm",
            "shadow_md",
            "shadow_lg",
        ]

    def _compute_company_count(self):
        for record in self:
            record.company_count = len(record.company_ids)

    def _compute_theme_flags(self):
        icp = self.env["ir.config_parameter"].sudo()
        default_theme_id = int(icp.get_param("nexa_ui_studio.default_theme_id", "0") or 0)
        current_company_theme_id = self.env.company.ui_theme_id.id if self.env.company.ui_theme_id else 0

        for rec in self:
            rec.is_global_default = rec.id == default_theme_id
            rec.is_current_company_theme = rec.id == current_company_theme_id

    @api.depends("version_major", "version_minor", "version_patch")
    def _compute_version_display(self):
        for rec in self:
            rec.version_display = f"{rec.version_major}.{rec.version_minor}.{rec.version_patch}"

    @api.depends(
        "token_navbar_bg",
        "token_text",
        "token_card_bg",
        "token_primary",
    )
    def _compute_contrast_metrics(self):
        for rec in self:
            navbar_ratio = _contrast_ratio(rec.token_navbar_bg, rec.token_text)
            surface_ratio = _contrast_ratio(rec.token_card_bg, rec.token_primary)

            rec.contrast_navbar = round(navbar_ratio, 2)
            rec.contrast_surface = round(surface_ratio, 2)

            min_ratio = min(navbar_ratio, surface_ratio)
            if min_ratio >= 4.5:
                rec.contrast_status = "good"
                rec.quality_recommendation = _("Ready for production")
            elif min_ratio >= 3.0:
                rec.contrast_status = "fair"
                rec.quality_recommendation = _("Needs contrast review")
            else:
                rec.contrast_status = "poor"
                rec.quality_recommendation = _("Not recommended until adjusted")

    @api.depends(
        "name",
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
        "radius_sm",
        "radius_md",
        "radius_lg",
    )
    def _compute_preview_html(self):
        for rec in self:
            rec.preview_html = f"""
                <div style="
                    background:{rec.token_content_bg};
                    border:1px solid {rec.token_border};
                    border-radius:{rec.radius_lg}px;
                    overflow:hidden;
                    margin-top:8px;
                ">
                    <div style="
                        background:{rec.token_navbar_bg};
                        color:{rec.token_text};
                        padding:12px 16px;
                        display:flex;
                        justify-content:space-between;
                        align-items:center;
                    ">
                        <strong>{rec.name or "Theme Preview"}</strong>
                        <span style="
                            background:{rec.token_primary};
                            color:#fff;
                            padding:4px 10px;
                            border-radius:999px;
                            font-size:12px;
                        ">v{rec.version_display}</span>
                    </div>

                    <div style="display:flex; min-height:220px;">
                        <div style="
                            width:220px;
                            background:{rec.token_sidebar_bg};
                            color:{rec.token_text};
                            padding:16px;
                        ">
                            <div style="
                                padding:10px 12px;
                                border-radius:{rec.radius_sm}px;
                                background:{rec.token_sidebar_hover_bg};
                                margin-bottom:8px;
                            ">Dashboard</div>
                            <div style="padding:10px 12px; margin-bottom:8px;">Sales</div>
                            <div style="padding:10px 12px; margin-bottom:8px;">CRM</div>
                            <div style="padding:10px 12px;">Accounting</div>
                        </div>

                        <div style="flex:1; padding:20px; background:{rec.token_content_bg};">
                            <div style="
                                background:{rec.token_card_bg};
                                border:1px solid {rec.token_border};
                                border-radius:{rec.radius_md}px;
                                padding:20px;
                            ">
                                <div style="font-size:18px; font-weight:600; color:#0f172a; margin-bottom:8px;">
                                    Theme Card
                                </div>
                                <div style="color:#64748b; margin-bottom:16px;">
                                    {rec.quality_recommendation or ""}
                                </div>

                                <div style="display:flex; gap:12px; align-items:center; flex-wrap:wrap;">
                                    <span style="
                                        background:{rec.token_primary};
                                        color:#fff;
                                        padding:10px 16px;
                                        border-radius:{rec.radius_md}px;
                                        display:inline-block;
                                    ">Primary Button</span>

                                    <span style="
                                        background:#fff;
                                        color:{rec.token_primary};
                                        border:1px solid {rec.token_border};
                                        padding:10px 16px;
                                        border-radius:{rec.radius_md}px;
                                        display:inline-block;
                                    ">Secondary</span>

                                    <span style="color:{rec.token_link}; font-weight:600;">
                                        Sample Link
                                    </span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            """

    @api.constrains(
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
    )
    def _check_hex_tokens(self):
        for record in self:
            for field_name in record._token_field_names():
                value = record[field_name] or ""
                if not HEX_COLOR_RE.fullmatch(value):
                    raise ValidationError(
                        _("Field '%s' must contain a valid HEX color like #5B3EFF.")
                        % record._fields[field_name].string
                    )

    @api.constrains("radius_sm", "radius_md", "radius_lg")
    def _check_radius_values(self):
        for record in self:
            if record.radius_sm < 0 or record.radius_md < 0 or record.radius_lg < 0:
                raise ValidationError(_("Radius values cannot be negative."))

    @api.constrains("version_major", "version_minor", "version_patch")
    def _check_version_values(self):
        for record in self:
            if record.version_major < 0 or record.version_minor < 0 or record.version_patch < 0:
                raise ValidationError(_("Version numbers cannot be negative."))

    def _get_duplicate_name(self):
        self.ensure_one()
        return _("%s Copy") % self.name

    def _get_unique_code(self, base_code):
        code = base_code
        index = 2
        while self.search_count([("code", "=", code)]):
            code = f"{base_code}_{index}"
            index += 1
        return code

    def _get_duplicate_code(self):
        self.ensure_one()
        return self._get_unique_code(f"{self.code}_copy")

    def _export_payload(self):
        self.ensure_one()
        return {
            "name": self.name,
            "code": self.code,
            "active": self.active,
            "category": self.category,
            "mode": self.mode,
            "density": self.density,
            "meta": {
                "schema_version": self.schema_version,
                "theme_version": self.version_display,
                "export_count": self.export_count,
            },
            "tokens": {name: self[name] for name in self._token_field_names()},
            "layout": {name: self[name] for name in self._layout_field_names()},
            "custom_css": self.custom_css or "",
            "notes": self.notes or "",
            "release_notes": self.release_notes or "",
        }

    def action_duplicate_theme(self):
        self.ensure_one()
        new_theme = self.copy(default={
            "name": self._get_duplicate_name(),
            "code": self._get_duplicate_code(),
            "is_system": False,
            "source_theme_id": self.id,
        })
        return {
            "type": "ir.actions.act_window",
            "name": _("Duplicated Theme"),
            "res_model": "nexa.ui.theme",
            "res_id": new_theme.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_quick_variant(self):
        self.ensure_one()
        new_theme = self.copy(default={
            "name": _("%s Variant") % self.name,
            "code": self._get_unique_code(f"{self.code}_variant"),
            "is_system": False,
            "source_theme_id": self.id,
        })
        return {
            "type": "ir.actions.act_window",
            "name": _("Quick Variant"),
            "res_model": "nexa.ui.theme",
            "res_id": new_theme.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_bump_patch_version(self):
        for rec in self:
            rec.version_patch += 1

    def action_apply_to_current_company(self):
        self.ensure_one()
        self.env.company.sudo().write({"ui_theme_id": self.id})
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Theme Applied"),
                "message": _("The theme has been applied to the current company."),
                "type": "success",
                "sticky": False,
                "next": {"type": "ir.actions.client", "tag": "reload"},
            },
        }

    def action_set_as_global_default(self):
        self.ensure_one()
        self.env["ir.config_parameter"].sudo().set_param("nexa_ui_studio.default_theme_id", self.id)
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Global Default Updated"),
                "message": _("This theme is now the global default theme."),
                "type": "success",
                "sticky": False,
            },
        }

    def action_reset_from_source_theme(self):
        self.ensure_one()
        if not self.source_theme_id:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("No Source Theme"),
                    "message": _("This theme has no source theme to reset from."),
                    "type": "warning",
                    "sticky": False,
                },
            }

        values = {
            "category": self.source_theme_id.category,
            "mode": self.source_theme_id.mode,
            "density": self.source_theme_id.density,
            "custom_css": self.source_theme_id.custom_css,
            "release_notes": self.source_theme_id.release_notes,
        }
        for field_name in self._token_field_names() + self._layout_field_names():
            values[field_name] = self.source_theme_id[field_name]

        self.write(values)

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Theme Reset"),
                "message": _("This theme has been reset from its source theme."),
                "type": "success",
                "sticky": False,
                "next": {"type": "ir.actions.client", "tag": "reload"},
            },
        }

    def action_export_theme(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_url",
            "url": f"/nexa_ui_studio/theme/export/{self.id}",
            "target": "self",
        }

    def unlink(self):
        for record in self:
            if record.is_system:
                raise ValidationError(_("System themes cannot be deleted."))
            if record.company_ids:
                raise ValidationError(_("You cannot delete a theme that is assigned to one or more companies."))
        return super().unlink()