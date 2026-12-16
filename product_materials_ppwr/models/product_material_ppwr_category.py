from odoo import fields, models


class ProductMaterialPpwrCategory(models.Model):
    _name = "product.material.ppwr.category"
    _description = "PPWR Category"
    # "primary" sorts before "reference": the categories in active use first.
    _order = "usage_level, name"

    name = fields.Char(required=True, translate=True)
    description = fields.Text(translate=True)
    usage_level = fields.Selection(
        selection=[
            ("primary", "Actively in Use (Primary)"),
            ("reference", "Available in Reference Table"),
        ],
        string="Usage Level in Odoo",
        required=True,
        default="reference",
    )
    active = fields.Boolean(default=True)
