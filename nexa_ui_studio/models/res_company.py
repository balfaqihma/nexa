from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    ui_theme_id = fields.Many2one(
        "nexa.ui.theme",
        string="UI Theme",
        ondelete="restrict",
    )