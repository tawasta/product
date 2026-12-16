from odoo import _, api, fields, models
from odoo.exceptions import UserError


class ProductComplianceAssessmentLine(models.Model):
    _name = "product.compliance.assessment.line"
    _description = "Compliance Assessment Line"
    _order = "assessment_id, sequence, id"

    assessment_id = fields.Many2one(
        comodel_name="product.compliance.assessment",
        string="Assessment",
        required=True,
        index=True,
        ondelete="cascade",
    )
    company_id = fields.Many2one(
        related="assessment_id.company_id",
        store=True,
        index=True,
    )
    requirement_id = fields.Many2one(
        comodel_name="product.compliance.requirement",
        string="Compliance Requirement",
        required=True,
        readonly=True,
        ondelete="restrict",
    )
    sequence = fields.Integer(readonly=True)
    # Code and name are copied when the assessment is created, so an archived
    # assessment keeps showing the requirement as it was assessed.
    code = fields.Char(readonly=True)
    name = fields.Char(string="Requirement", readonly=True)
    result_id = fields.Many2one(
        comodel_name="product.compliance.result",
        string="Result",
        ondelete="restrict",
    )
    result_description = fields.Text(related="result_id.description")
    note = fields.Char()

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines.assessment_id._check_editable()
        return lines

    def write(self, vals):
        if {"assessment_id", "requirement_id", "code", "name"} & set(vals):
            raise UserError(
                _(
                    "The requirement of an assessment line cannot be changed. "
                    "Create a new assessment to assess the product against "
                    "other requirements."
                )
            )
        self.assessment_id._check_editable()
        return super().write(vals)

    def unlink(self):
        self.assessment_id._check_editable()
        return super().unlink()

    def action_open_guidance(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.requirement_id.display_name,
            "res_model": "product.compliance.requirement",
            "res_id": self.requirement_id.id,
            "view_mode": "form",
            "views": [
                (
                    self.env.ref(
                        "product_compliance_assessment."
                        "product_compliance_requirement_view_form_guidance"
                    ).id,
                    "form",
                )
            ],
            "target": "new",
        }
