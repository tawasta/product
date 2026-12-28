from odoo import fields, models


class ProductCategory(models.Model):
    _inherit = "product.category"

    compliance_requirement_ids = fields.Many2many(
        comodel_name="product.compliance.requirement",
        relation="product_category_compliance_requirement_rel",
        column1="categ_id",
        column2="requirement_id",
        string="Mandatory Compliance Requirements",
        help="Compliance requirements that every product of this category "
        "is assessed against.",
    )
