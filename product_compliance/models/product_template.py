from odoo import _, api, fields, models
from odoo.exceptions import UserError

from .product_compliance_result import COMPLIANCE_OUTCOMES
from .product_product import COMPLIANCE_STATUSES


class ProductTemplate(models.Model):
    _inherit = "product.template"

    compliance_status = fields.Selection(
        selection=COMPLIANCE_STATUSES,
        string="Compliance Assessment Status",
        compute="_compute_compliance_status",
        search="_search_compliance_status",
        help="Why a variant of the product needs a new compliance assessment.",
    )
    compliance_result = fields.Selection(
        selection=COMPLIANCE_OUTCOMES,
        string="Compliance Result",
        compute="_compute_compliance_result",
        search="_search_compliance_result",
        help="The least favourable result of the valid assessments of the "
        "variants.",
    )

    @api.depends("product_variant_ids.compliance_result")
    def _compute_compliance_result(self):
        order = [outcome for outcome, _label in COMPLIANCE_OUTCOMES]
        for template in self:
            results = set(template.product_variant_ids.mapped("compliance_result"))
            template.compliance_result = next(
                (outcome for outcome in order if outcome in results), False
            )

    def _search_compliance_result(self, operator, value):
        if operator not in ("=", "!=") or not value:
            raise UserError(_("Unsupported search on the compliance result."))
        variants = self.env["product.product"].search(
            [("compliance_result", "!=", False)]
        )
        # The result of a template is the least favourable one of its variants.
        templates = variants.product_tmpl_id.filtered(
            lambda template: template.compliance_result == value
        )
        return [("id", "in" if operator == "=" else "not in", templates.ids)]

    @api.depends("product_variant_ids.compliance_status")
    def _compute_compliance_status(self):
        # The most urgent status of the variants, in the order of the selection.
        order = [status for status, _label in COMPLIANCE_STATUSES]
        for template in self:
            statuses = set(template.product_variant_ids.mapped("compliance_status"))
            template.compliance_status = next(
                (status for status in order if status in statuses), False
            )

    def _search_compliance_status(self, operator, value):
        if operator not in ("=", "!="):
            raise UserError(
                _("Unsupported search on the compliance assessment status.")
            )
        # Active variants, as in the compute.
        variants = self.env["product.product"].search(
            [("compliance_status", "!=", False)]
        )
        templates = variants.product_tmpl_id
        if value:
            # The status of a template is the most urgent one of its variants.
            templates = templates.filtered(
                lambda template: template.compliance_status == value
            )
        positive = (operator == "=") == bool(value)
        return [("id", "in" if positive else "not in", templates.ids)]

    def action_open_compliance_assessment(self):
        """Open the valid assessment of the only variant of the product."""
        self.ensure_one()
        return self.product_variant_ids.action_open_compliance_assessment()

    def action_open_variant_compliance(self):
        """Compliance is assessed per variant, so open the variant form,
        which has the compliance page."""
        self.ensure_one()
        variants = self.product_variant_ids
        form_view = self.env.ref("product.product_normal_form_view")
        action = {
            "type": "ir.actions.act_window",
            "name": _("Compliance"),
            "res_model": "product.product",
            "context": {"create": False},
        }
        if len(variants) == 1:
            action.update(
                {
                    "res_id": variants.id,
                    "view_mode": "form",
                    "views": [(form_view.id, "form")],
                }
            )
            return action
        if self.env.context.get("compliance_required_only"):
            # From the warning: show the variants that need an assessment.
            action["context"]["search_default_compliance_assessment_required"] = 1
        if self.env.context.get("compliance_result_only"):
            # From the warning: show the variants rejected or to investigate.
            action["context"].update(
                {
                    "search_default_compliance_result_rejected": 1,
                    "search_default_compliance_result_investigation": 1,
                }
            )
        action.update(
            {
                "domain": [("id", "in", variants.ids)],
                "view_mode": "tree,form",
                "views": [(False, "tree"), (form_view.id, "form")],
            }
        )
        return action
