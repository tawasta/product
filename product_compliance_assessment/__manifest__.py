##############################################################################
#
#    Author: Futural Oy
#    Copyright 2026- Futural Oy (https://futural.fi)
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program. If not, see http://www.gnu.org/licenses/agpl.html
#
##############################################################################

{
    "name": "Product Compliance Assessment",
    "summary": "Mandatory compliance requirements per product category, "
    "assessed per product variant",
    "version": "17.0.1.0.0",
    "category": "Product",
    "website": "https://github.com/tawasta/product",
    "author": "Futural",
    "license": "AGPL-3",
    "application": False,
    "installable": True,
    "depends": ["mail", "stock"],
    "data": [
        "security/ir.model.access.csv",
        "security/product_compliance_security.xml",
        "data/ir_cron_data.xml",
        "views/product_compliance_requirement_group_views.xml",
        "views/product_compliance_requirement_views.xml",
        "views/product_compliance_result_views.xml",
        "views/product_compliance_assessment_views.xml",
        "views/product_category_views.xml",
        "views/product_product_views.xml",
        "views/product_template_views.xml",
        "views/menus.xml",
    ],
}
