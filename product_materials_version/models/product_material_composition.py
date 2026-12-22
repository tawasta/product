import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

INITIAL_VERSION = "001"
VERSION_PATTERN = re.compile(r"(?!000)[0-9]{3}")


class ProductMaterialComposition(models.Model):
    _inherit = "product.material.composition"

    version = fields.Char(
        default=INITIAL_VERSION,
        required=True,
        copy=False,
        tracking=True,
        help="Running number 001-999, maintained manually. Increase it by one only "
        "when the part changes so that the previous and the new version must be told "
        "apart: the material or its grade, the structure, layers, dimensions or "
        "weight, a property that affects the recycling, waste or PPWR "
        "classification, or the compliance, e.g. new evidence. Describe in the notes "
        "what changed and from which date the new version is in use.",
    )
    version_date = fields.Date(
        string="Version Valid From",
        copy=False,
        tracking=True,
        help="The date from which the version is in use. The date can be in the "
        "future. Mandatory from version 002 onwards.",
    )

    @api.constrains("version")
    def _check_version(self):
        for composition in self:
            if not VERSION_PATTERN.fullmatch(composition.version or ""):
                raise ValidationError(
                    _("Enter the version as a three-digit number between 001 and 999.")
                )

    @api.constrains("version", "version_date")
    def _check_version_date(self):
        for composition in self:
            if composition.version != INITIAL_VERSION and not composition.version_date:
                raise ValidationError(
                    _(
                        "Enter the date from which version %(version)s is valid.",
                        version=composition.version,
                    )
                )

    @api.onchange("version")
    def _onchange_version(self):
        if self.version and self.version.isdigit():
            self.version = self.version.zfill(3)
