.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=====================
Product Recyclability
=====================

* Adds the recyclability percentage, from 0 to 100, to the product variant.
* The recyclability class is computed from the percentage: A at least 95 %, B at
  least 80 % and C at least 70 %. Below 70 %, and when no percentage is entered,
  the product has no class. The class is mandatory from 2030.

Configuration
=============
No configuration is needed.

Usage
=====
* Enter the recyclability percentage on the General Information page of the product
  variant. On a product with one variant, it is entered on the product form, also
  when the product is created. On a product with several variants, it is entered
  on each variant: open it from the Variants button of the product form, where it is
  in the Logistics group, or from the product variant list.
* The percentage is empty until it is entered. It has two decimals, and a value
  outside 0–100 is refused.
* Services have no recyclability: the fields are not shown on them.
* The recyclability class is shown next to the percentage and follows it as it is
  entered.

Known issues / Roadmap
======================
* Odoo stores an empty number as zero, so an entered 0 % is shown empty as well.
  Neither has a recyclability class.

Credits
=======

Contributors
------------

* Valtteri Lattu <valtteri.lattu@futural.fi>

Maintainer
----------

.. image:: https://futural.fi/templates/tawastrap/images/logo.png
   :alt: Futural Oy
   :target: https://futural.fi/

This module is maintained by Futural Oy
