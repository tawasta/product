from odoo import fields, models


class ProductComplianceRequirementGroup(models.Model):
    _name = "product.compliance.requirement.group"
    _description = "Compliance Requirement Group"
    _order = "sequence, name, id"

    name = fields.Char(string="Requirement Group", required=True, translate=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    requirement_ids = fields.One2many(
        comodel_name="product.compliance.requirement",
        inverse_name="group_id",
        string="Requirements",
    )
