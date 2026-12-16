from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

# The lowest recyclability percentage of each class, the best class first.
RECYCLABILITY_CLASS_THRESHOLDS = [("A", 95.0), ("B", 80.0), ("C", 70.0)]
RECYCLABILITY_CLASSES = [
    (recyclability_class, recyclability_class)
    for recyclability_class, _threshold in RECYCLABILITY_CLASS_THRESHOLDS
]
# Stored as shown, so that the class always matches the percentage on the form.
RECYCLABILITY_PERCENTAGE_DIGITS = (5, 2)
RECYCLABILITY_PERCENTAGE_HELP = (
    "The recyclability of the product in percent, from 0 to 100. Empty when not "
    "entered."
)
RECYCLABILITY_CLASS_HELP = (
    "Recyclability class from the recyclability percentage: A at least 95 %, B at "
    "least 80 % and C at least 70 %. Mandatory from 2030."
)


def get_recyclability_class(percentage):
    """The best class whose threshold the percentage reaches, or False."""
    return next(
        (
            recyclability_class
            for recyclability_class, threshold in RECYCLABILITY_CLASS_THRESHOLDS
            if percentage >= threshold
        ),
        False,
    )


class ProductProduct(models.Model):
    _inherit = "product.product"

    recyclability_percentage = fields.Float(
        string="Recyclability %",
        digits=RECYCLABILITY_PERCENTAGE_DIGITS,
        help=RECYCLABILITY_PERCENTAGE_HELP,
    )
    # Stored to filter and group the products by their class.
    recyclability_class = fields.Selection(
        selection=RECYCLABILITY_CLASSES,
        compute="_compute_recyclability_class",
        store=True,
        help=RECYCLABILITY_CLASS_HELP,
    )

    @api.depends("recyclability_percentage")
    def _compute_recyclability_class(self):
        for product in self:
            product.recyclability_class = get_recyclability_class(
                product.recyclability_percentage
            )

    @api.constrains("recyclability_percentage")
    def _check_recyclability_percentage(self):
        if any(not 0 <= product.recyclability_percentage <= 100 for product in self):
            raise ValidationError(
                _("The recyclability percentage must be between 0 and 100.")
            )
