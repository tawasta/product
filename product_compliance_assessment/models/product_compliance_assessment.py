from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools import format_date

from .product_compliance_result import COMPLIANCE_OUTCOMES


class ProductComplianceAssessment(models.Model):
    _name = "product.compliance.assessment"
    _inherit = ["mail.thread"]
    _description = "Compliance Assessment"
    _order = "date_start desc, id desc"
    _check_company_auto = True

    product_id = fields.Many2one(
        comodel_name="product.product",
        string="Product",
        required=True,
        readonly=True,
        index=True,
        ondelete="cascade",
        check_company=True,
    )
    categ_id = fields.Many2one(
        comodel_name="product.category",
        string="Product Category",
        readonly=True,
        help="Product category of the product when the assessment was created.",
    )
    company_id = fields.Many2one(
        related="product_id.company_id",
        store=True,
        index=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Supplier",
        check_company=True,
    )
    date_start = fields.Date(
        string="Valid From",
        required=True,
        default=fields.Date.context_today,
    )
    date_end = fields.Date(string="Valid To")
    active = fields.Boolean(default=True)
    line_ids = fields.One2many(
        comodel_name="product.compliance.assessment.line",
        inverse_name="assessment_id",
        string="Requirements",
    )
    result = fields.Selection(
        selection=COMPLIANCE_OUTCOMES,
        string="Overall Result",
        compute="_compute_result",
        # Stored, so that assessments and products can be filtered by it.
        store=True,
        help="Rejected when a requirement is rejected, Requires Investigation "
        "when a requirement requires investigation or has no result, and "
        "Approved when every requirement is approved.",
    )

    _sql_constraints = [
        (
            "date_check",
            "CHECK(date_end IS NULL OR date_end >= date_start)",
            "The end of validity cannot be before its start.",
        ),
    ]

    @api.depends("product_id", "date_start")
    def _compute_display_name(self):
        for assessment in self:
            assessment.display_name = _(
                "%(product)s, valid from %(date)s",
                product=assessment.product_id.display_name,
                date=format_date(self.env, assessment.date_start),
            )

    @api.depends("line_ids.result_id.outcome")
    def _compute_result(self):
        for assessment in self:
            assessment.result = assessment._get_result()

    def _get_result(self):
        self.ensure_one()
        if not self.line_ids:
            return "investigation"
        # A line without a result has not been assessed yet.
        outcomes = {line.result_id.outcome or "investigation" for line in self.line_ids}
        return next(
            outcome for outcome, _label in COMPLIANCE_OUTCOMES if outcome in outcomes
        )

    @api.model
    def _cron_archive_expired(self):
        """Archive the valid assessments whose validity has ended, and note it
        on the assessment and on the product."""
        today = fields.Date.context_today(self)
        # sudo: the scheduled action archives the assessments of every company,
        # also when an administrator sets it to run as a user whom the record
        # rule limits to some companies.
        expired = self.sudo().search([("date_end", "<", today)])
        if not expired:
            return
        expired.action_archive()
        bodies = {
            assessment: assessment._get_expiry_note_body() for assessment in expired
        }
        # Logged without notifications: the notes are for the history only.
        expired._message_log_batch(
            {assessment.id: body for assessment, body in bodies.items()}
        )
        expired.product_id._message_log_batch(
            {assessment.product_id.id: body for assessment, body in bodies.items()}
        )

    def _get_expiry_note_body(self):
        self.ensure_one()
        # The scheduled action has no language, so the note is written in the
        # language of the company that owns the product.
        company = self.company_id or self.env.company
        assessment = self.with_context(lang=company.partner_id.lang)
        return assessment._format_expiry_note_body()

    def _format_expiry_note_body(self):
        return _(
            "The compliance assessment was archived automatically, as its "
            "validity ended on %(date)s.",
            date=format_date(self.env, self.date_end),
        )

    @api.constrains("active", "product_id")
    def _check_single_active(self):
        products = self.filtered("active").product_id
        if not products:
            return
        # sudo: the check must also see the assessments of other companies,
        # which the record rule hides from the user.
        groups = self.sudo()._read_group(
            domain=[("product_id", "in", products.ids), ("active", "=", True)],
            groupby=["product_id"],
            having=[("__count", ">", 1)],
        )
        if groups:
            raise ValidationError(
                _(
                    "A product can have only one valid compliance assessment. "
                    "Archive the valid assessment of %(products)s first.",
                    products=", ".join(product.display_name for (product,) in groups),
                )
            )

    def write(self, vals):
        if {"product_id", "categ_id"} & set(vals):
            raise UserError(
                _(
                    "The product of a compliance assessment cannot be changed. "
                    "Create a new assessment for the product instead."
                )
            )
        if vals.get("active"):
            self._check_restore_allowed()
        if set(vals) - {"active"}:
            self._check_editable()
        return super().write(vals)

    def action_archive(self):
        # Also from the action menu: an archived assessment cannot be changed,
        # so its validity is ended now.
        self._end_validity(fields.Date.context_today(self))
        return super().action_archive()

    def _end_validity(self, date_end):
        """End an open-ended validity on date_end, or on the start date when
        the assessment started later, so the history shows when each
        assessment was valid."""
        open_ended = self.filtered(
            lambda assessment: assessment.active and not assessment.date_end
        )
        for end, to_close in open_ended.grouped(
            lambda assessment: max(date_end, assessment.date_start)
        ).items():
            to_close.write({"date_end": end})

    # Duplicating is refused on purpose, so super() is never called.
    def copy(self, default=None):  # pylint: disable=method-required-super
        raise UserError(
            _(
                "A compliance assessment cannot be duplicated, as its lines come "
                "from the product category. Create a new assessment on the product."
            )
        )

    def _check_restore_allowed(self):
        """Restoring would let an archived assessment be changed, so the
        history is protected from everyone but Inventory administrators."""
        archived = self.filtered(lambda assessment: not assessment.active)
        if archived and not self.env.user.has_group("stock.group_stock_manager"):
            raise UserError(
                _(
                    "Only Inventory administrators can restore an archived "
                    "compliance assessment. Create a new assessment for the "
                    "product instead."
                )
            )

    def _get_form_action(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "views": [(False, "form")],
            "target": "current",
        }

    def _check_editable(self):
        if self.filtered(lambda assessment: not assessment.active):
            raise UserError(
                _(
                    "An archived compliance assessment cannot be changed. "
                    "Create a new assessment for the product instead."
                )
            )
