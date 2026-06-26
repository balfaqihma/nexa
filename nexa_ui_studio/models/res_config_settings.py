from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    nexa_ui_studio_enabled = fields.Boolean(string="Enable Nexa UI Studio")
    nexa_default_theme_id = fields.Many2one("nexa.ui.theme", string="Global Default Theme")
    nexa_allow_company_override = fields.Boolean(string="Allow Company Theme Override")

    @api.model
    def get_values(self):
        res = super().get_values()
        icp = self.env["ir.config_parameter"].sudo()

        enabled = icp.get_param("nexa_ui_studio.enabled", "True") == "True"
        default_theme_id = int(icp.get_param("nexa_ui_studio.default_theme_id", "0") or 0)
        allow_company_override = icp.get_param("nexa_ui_studio.allow_company_override", "True") == "True"

        res.update(
            nexa_ui_studio_enabled=enabled,
            nexa_default_theme_id=default_theme_id or False,
            nexa_allow_company_override=allow_company_override,
        )
        return res

    def set_values(self):
        super().set_values()
        icp = self.env["ir.config_parameter"].sudo()
        for rec in self:
            icp.set_param("nexa_ui_studio.enabled", "True" if rec.nexa_ui_studio_enabled else "False")
            icp.set_param("nexa_ui_studio.default_theme_id", rec.nexa_default_theme_id.id or 0)
            icp.set_param("nexa_ui_studio.allow_company_override", "True" if rec.nexa_allow_company_override else "False")