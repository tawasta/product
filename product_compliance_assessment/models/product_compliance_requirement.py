from odoo import _, api, fields, models


class ProductComplianceRequirement(models.Model):
    _name = "product.compliance.requirement"
    _description = "Compliance Requirement"
    _order = "sequence, code, id"
    _rec_names_search = ["code", "name"]

    code = fields.Char(
        required=True,
        help="Identifier of the requirement, for example the section of the "
        "standard such as 3.1.7.",
    )
    name = fields.Char(string="Requirement", required=True, translate=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    group_id = fields.Many2one(
        comodel_name="product.compliance.requirement.group",
        string="Requirement Group",
        index=True,
        ondelete="restrict",
        help="The entity the requirement belongs to, for example hazardous "
        "substances or supply chain and deforestation.",
    )
    purpose = fields.Html(
        string="What It Is For",
        translate=True,
        help="Why the requirement exists and what it protects.",
    )
    verification_method = fields.Html(
        string="How to Verify",
        translate=True,
        help="How compliance with the requirement is verified.",
    )
    nonconformity_action = fields.Html(
        string="What Happens If Not Compliant",
        translate=True,
        help="What happens when a product does not meet the requirement.",
    )
    # The inverse of product.category.compliance_requirement_ids (same relation
    # table). Requirements are linked on the product category; here they are
    # shown only.
    categ_ids = fields.Many2many(
        comodel_name="product.category",
        relation="product_category_compliance_requirement_rel",
        column1="requirement_id",
        column2="categ_id",
        string="Product Categories",
        readonly=True,
        help="Product categories in which this requirement is mandatory. "
        "Link the requirement on the product category.",
    )

    _sql_constraints = [
        (
            "code_uniq",
            "unique(code)",
            "A compliance requirement with this code already exists.",
        ),
    ]

    @api.depends("code", "name")
    def _compute_display_name(self):
        for requirement in self:
            requirement.display_name = " ".join(
                filter(None, [requirement.code, requirement.name])
            )

    def copy_data(self, default=None):
        # The code is unique: give the copy a code of its own.
        default = dict(default or {})
        default.setdefault("code", _("%s (copy)", self.code))
        return super().copy_data(default=default)
