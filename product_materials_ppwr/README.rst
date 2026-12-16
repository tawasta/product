.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

======================
Product Materials PPWR
======================

Adds the component layer and the PPWR category (EU Packaging and Packaging Waste
Regulation) to the material compositions of products. The PPWR category is
mandatory on packaging materials.

Configuration
=============

* Create the PPWR categories in Inventory > Configuration > PPWR Categories. Each
  category has a name, which can be translated, a description and its usage level
  in Odoo: Actively in Use (Primary) or Available in Reference Table.
* A category that is no longer used is archived: the materials that use it keep it.

Usage
=====

* The Component Layer and PPWR Category fields are on the material and packaging
  material rows of the product, the product variant and the material composition
  list.
* The PPWR category is mandatory when the type of the row is packaging. On product
  material rows it is optional.
* In the category selection, the categories in active use are listed first.

Known issues / Roadmap
======================

* Packaging material rows created before the installation have no PPWR category.
  The category is asked when such a row is edited in a form or its type is changed.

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
