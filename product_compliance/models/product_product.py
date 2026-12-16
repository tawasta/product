from datetime import timedelta

from odoo import Command, _, api, fields, models
from odoo.exceptions import UserError

COMPLIANCE_STATUSES = [
    ("missing", "Missing"),
    ("outdated", "Outdated"),
    ("expired", "Expired"),
]


class ProductProduct(models.Model):
    _inherit = "product.product"

    compliance_assessment_ids = fields.One2many(
        comodel_name="product.compliance.assessment",
        inverse_name="product_id",
        string="Compliance Assessments",
    )
    compliance_assessment_count = fields.Integer(
        string="Compliance Assessment Count",
        compute="_compute_compliance_assessment_count",
    )
    current_compliance_assessment_id = fields.Many2one(
        comodel_name="product.compliance.assessment",
        string="Valid Compliance Assessment",
        compute="_compute_current_compliance_assessment_id",
        # Stored, so that the related fields below are recomputed when the
        # assessment changes, and products can be searched by it.
        store=True,
        index="btree_not_null",
    )
    # Read-only on the product: Inventory users may not write products, so
    # the assessment is edited on its own form.
    current_compliance_assessment_partner_id = fields.Many2one(
        related="current_compliance_assessment_id.partner_id",
    )
    current_compliance_assessment_date_start = fields.Date(
        related="current_compliance_assessment_id.date_start",
    )
    current_compliance_assessment_date_end = fields.Date(
        related="current_compliance_assessment_id.date_end",
    )
    current_compliance_assessment_line_ids = fields.One2many(
        related="current_compliance_assessment_id.line_ids",
    )
    current_compliance_assessment_outdated = fields.Boolean(
        compute="_compute_current_compliance_assessment_outdated",
    )
    current_compliance_assessment_expired = fields.Boolean(
        compute="_compute_current_compliance_assessment_expired",
    )
    compliance_result = fields.Selection(
        related="current_compliance_assessment_id.result",
        string="Compliance Result",
    )
    category_compliance_requirement_ids = fields.Many2many(
        related="categ_id.compliance_requirement_ids",
    )
    compliance_status = fields.Selection(
        selection=COMPLIANCE_STATUSES,
        string="Compliance Assessment Status",
        compute="_compute_compliance_status",
        search="_search_compliance_status",
        help="Why the product needs a new compliance assessment. Empty when the "
        "valid assessment is up to date or the product category has no "
        "mandatory requirements.",
    )

    def _compute_compliance_assessment_count(self):
        groups = (
            self.env["product.compliance.assessment"]
            .with_context(active_test=False)
            ._read_group(
                domain=[("product_id", "in", self._origin.ids)],
                groupby=["product_id"],
                aggregates=["__count"],
            )
        )
        counts = dict(groups)
        for product in self:
            product.compliance_assessment_count = counts.get(product._origin, 0)

    @api.depends("compliance_assessment_ids.active")
    def _compute_current_compliance_assessment_id(self):
        for product in self:
            product.current_compliance_assessment_id = (
                product.compliance_assessment_ids.filtered("active")[:1]
            )

    @api.depends(
        "categ_id.compliance_requirement_ids",
        "current_compliance_assessment_id.categ_id",
        "current_compliance_assessment_id.line_ids.requirement_id",
    )
    def _compute_current_compliance_assessment_outdated(self):
        for product in self:
            assessment = product.current_compliance_assessment_id
            product.current_compliance_assessment_outdated = bool(assessment) and (
                assessment.categ_id != product.categ_id
                or assessment.line_ids.requirement_id
                != product.categ_id.compliance_requirement_ids
            )

    @api.depends("current_compliance_assessment_date_end")
    def _compute_current_compliance_assessment_expired(self):
        today = fields.Date.context_today(self)
        for product in self:
            date_end = product.current_compliance_assessment_date_end
            product.current_compliance_assessment_expired = (
                bool(date_end) and date_end < today
            )

    @api.depends(
        "categ_id.compliance_requirement_ids",
        "current_compliance_assessment_id",
        "current_compliance_assessment_outdated",
        "current_compliance_assessment_expired",
    )
    def _compute_compliance_status(self):
        for product in self:
            product.compliance_status = product._get_compliance_status()

    def _get_compliance_status(self):
        self.ensure_one()
        # A product that is being created cannot be assessed yet.
        if not self._origin or not self.categ_id.compliance_requirement_ids:
            return False
        if not self.current_compliance_assessment_id:
            return "missing"
        if self.current_compliance_assessment_outdated:
            return "outdated"
        if self.current_compliance_assessment_expired:
            return "expired"
        return False

    def _search_compliance_status(self, operator, value):
        if operator not in ("=", "!="):
            raise UserError(
                _("Unsupported search on the compliance assessment status.")
            )
        # Archived products too, so that the filter works with the Archived one.
        products = self.with_context(active_test=False)
        # Explicitly active: the products are searched without active_test, and
        # archived requirements of the category do not count.
        required = [
            ("categ_id.compliance_requirement_ids", "any", [("active", "=", True)])
        ]
        missing = products.search(
            required + [("current_compliance_assessment_id", "=", False)]
        )
        # Outdated and expired depend on the assessment lines and on today, so
        # they are computed only for the products that have an assessment.
        # Computed in the caller's context, as archived requirements of the
        # category do not count.
        assessed = products.search(
            required + [("current_compliance_assessment_id", "!=", False)]
        ).with_env(self.env)
        matching = missing | assessed.filtered("compliance_status")
        if value:
            matching = matching.filtered(
                lambda product: product.compliance_status == value
            )
        else:
            # "Status is set" is the negation of "status is empty".
            operator = "!=" if operator == "=" else "="
        return [("id", "in" if operator == "=" else "not in", matching.ids)]

    def action_new_compliance_assessment(self):
        """Replace the valid assessment with a new one that has the current
        mandatory requirements of the product category."""
        categories = self.categ_id.filtered(
            lambda categ: not categ.compliance_requirement_ids
        )
        if categories:
            raise UserError(
                _(
                    "The product category %(categories)s has no mandatory "
                    "compliance requirements. Add the requirements to the "
                    "category before assessing its products.",
                    categories=", ".join(categories.mapped("display_name")),
                )
            )
        vals_list = [product._prepare_compliance_assessment_vals() for product in self]
        # The new assessment starts today, so the replaced one ends yesterday.
        yesterday = fields.Date.context_today(self) - timedelta(days=1)
        replaced = self.current_compliance_assessment_id
        replaced._end_validity(yesterday)
        replaced.action_archive()
        assessments = self.env["product.compliance.assessment"].create(vals_list)
        if len(assessments) == 1:
            return assessments._get_form_action()
        return False

    def action_open_compliance_assessment(self):
        self.ensure_one()
        return self.current_compliance_assessment_id._get_form_action()

    def action_archive_compliance_assessment(self):
        self.current_compliance_assessment_id.action_archive()

    def action_open_compliance_assessment_history(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "product_compliance.product_compliance_assessment_action"
        )
        action.update(
            {
                "name": _("Assessment History"),
                "domain": [("product_id", "=", self.id)],
                "context": {"active_test": False},
            }
        )
        return action

    def _prepare_compliance_assessment_vals(self):
        self.ensure_one()
        return {
            "product_id": self.id,
            "categ_id": self.categ_id.id,
            # The supplier usually stays the same, so it is not asked again.
            "partner_id": self.current_compliance_assessment_id.partner_id.id,
            "line_ids": [
                Command.create(
                    {
                        "requirement_id": requirement.id,
                        "sequence": requirement.sequence,
                        "code": requirement.code,
                        "name": requirement.name,
                    }
                )
                for requirement in self.categ_id.compliance_requirement_ids
            ],
        }
