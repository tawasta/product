from odoo import api, fields, models

from .product_product import (
    RECYCLABILITY_CLASSES,
    RECYCLABILITY_PERCENTAGE_DIGITS,
    get_recyclability_class,
)


class ProductTemplate(models.Model):
    _inherit = "product.template"

    # Values of the variant: a product with one variant is edited on the
    # product form, as the weight and the volume are.
    recyclability_percentage = fields.Float(
        string="Recyclability %",
        compute="_compute_recyclability_percentage",
        inverse="_inverse_recyclability_percentage",
        digits=RECYCLABILITY_PERCENTAGE_DIGITS,
        help="The recyclability of the product in percent, from 0 to 100. "
        "Empty when not entered.",
    )
    recyclability_class = fields.Selection(
        selection=RECYCLABILITY_CLASSES,
        compute="_compute_recyclability_class",
        help="Recyclability class from the recyclability percentage: A at least "
        "95 %, B at least 80 % and C at least 70 %. Mandatory from 2030.",
    )

    @api.depends("product_variant_ids.recyclability_percentage")
    def _compute_recyclability_percentage(self):
        self._compute_template_field_from_variant_field("recyclability_percentage")

    # From the percentage of the form, so that the class follows what is entered.
    @api.depends("recyclability_percentage")
    def _compute_recyclability_class(self):
        for template in self:
            template.recyclability_class = get_recyclability_class(
                template.recyclability_percentage
            )

    def _inverse_recyclability_percentage(self):
        self._set_product_variant_field("recyclability_percentage")

    def _get_related_fields_variant_template(self):
        # A new product has no variant when the inverse runs: the value is
        # written again once the variant exists.
        return super()._get_related_fields_variant_template() + [
            "recyclability_percentage"
        ]
