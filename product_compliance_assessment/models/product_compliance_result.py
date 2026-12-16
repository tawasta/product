from odoo import _, api, fields, models

# In the order of precedence: one line decides the result of the assessment.
COMPLIANCE_OUTCOMES = [
    ("rejected", "Rejected"),
    ("investigation", "Requires Investigation"),
    ("approved", "Approved"),
]


class ProductComplianceResult(models.Model):
    _name = "product.compliance.result"
    _description = "Compliance Result Option"
    _order = "sequence, code, id"
    _rec_names_search = ["code", "name"]

    code = fields.Char(required=True, help="Short code of the option, such as 04.")
    name = fields.Char(string="Result", required=True, translate=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    description = fields.Text(
        translate=True,
        help="What the option means. Shown to the assessor with the result.",
    )
    usage = fields.Text(
        string="When to Choose?",
        translate=True,
    )
    outcome = fields.Selection(
        selection=COMPLIANCE_OUTCOMES,
        required=True,
        # Not approved by default: an option is approving only when so defined.
        default="investigation",
        help="How the option counts in the overall result of the assessment.",
    )

    _sql_constraints = [
        (
            "code_uniq",
            "unique(code)",
            "A result option with this code already exists.",
        ),
    ]

    @api.depends("code", "name")
    def _compute_display_name(self):
        for result in self:
            result.display_name = " ".join(filter(None, [result.code, result.name]))

    def copy_data(self, default=None):
        # The code is unique: give the copy a code of its own.
        default = dict(default or {})
        default.setdefault("code", _("%s (copy)", self.code))
        return super().copy_data(default=default)
