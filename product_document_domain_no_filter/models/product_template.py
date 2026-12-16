from odoo import models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    def action_open_documents(self):
        res = super().action_open_documents()
        res["context"].update(
            {
                "search_default_context_template": False,
            }
        )
        return res
