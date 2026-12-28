from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ProductMaterialComposition(models.Model):
    _inherit = "product.material.composition"

    component_layer = fields.Char(tracking=True)
    ppwr_category_id = fields.Many2one(
        comodel_name="product.material.ppwr.category",
        string="PPWR Category",
        ondelete="restrict",
        tracking=True,
        help="Mandatory for packaging materials.",
    )

    @api.constrains("type", "ppwr_category_id")
    def _check_ppwr_category_id(self):
        if self.filtered(
            lambda composition: composition.type == "product_packaging"
            and not composition.ppwr_category_id
        ):
            raise ValidationError(_("A packaging material requires a PPWR category."))
