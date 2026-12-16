.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=============================
Product Compliance Assessment
=============================

* Compliance requirements, for example section 3.1.7 of a standard, are defined once
  with a code, a requirement group and three guidance texts: what the requirement is
  for, how compliance is verified, and what happens when a product does not meet it.
* Requirement groups, for example hazardous substances or supply chain and
  deforestation, group the requirements.
* Each product category lists its mandatory requirements. The requirements are added
  on the product category; the requirement shows the product categories it is linked
  to.
* Each product variant has one valid compliance assessment with a supplier and a
  validity period. The assessment has one line per mandatory requirement of the
  product category, and the result of each line is chosen from the result options,
  with an optional note.
* Creating a new assessment archives the valid one, so the earlier assessments stay
  as history. An archived assessment cannot be changed. A product can never have more
  than one valid assessment.

Configuration
=============
* Inventory > Configuration > Products > Requirement Groups: create the groups of
  the requirements.
* Inventory > Configuration > Products > Compliance Requirements: create the
  requirements, choose their group and write their guidance.
* Inventory > Configuration > Products > Product Categories: add the mandatory
  requirements to each product category.
* Inventory > Configuration > Products > Compliance Result Options: define the options
  of the result list. Each option has a code, a description, when to choose it and
  its outcome: Approved, Rejected or Requires Investigation. A new option requires
  investigation until its outcome is set. The module creates no options: they are
  defined in Odoo, as they change over time.
* The scheduled action Compliance: Archive Expired Assessments runs once a day.
* Requirement groups, requirements and result options are maintained by Inventory
  administrators.

Usage
=====
* Open a product variant and its Compliance page. On a product without variants, the
  Compliance button of the product form opens the variant.
* The page shows the valid assessment. Create Assessment creates it from the mandatory
  requirements of the product category and opens it. On the assessment, choose the
  supplier, the validity period and the result of each requirement. Open Assessment
  opens the valid assessment for changes. The information button of a line shows the
  guidance of the requirement.
* Create New Assessment archives the valid assessment and creates a new one with the
  current requirements. The supplier is copied, and an open-ended validity of the
  archived assessment ends the day before, or on its start date when it started the
  same day. Archiving an assessment, with Archive Assessment or from the action menu
  of the assessment, ends an open-ended validity on the same day.
* The overall result of an assessment comes from the outcomes of its lines: Rejected
  when a requirement is rejected, Requires Investigation when a requirement requires
  investigation or has no result, and Approved when every requirement is approved.
  It is shown on the assessment, in the assessment list and on the Compliance page of
  the product, and the assessments can be filtered and grouped by it. Changing the
  outcome of an option also changes the overall result of the assessments that use
  it, archived ones included.
* Once a day, the valid assessments whose validity has ended are archived, and an
  internal note on the assessment and on the product variant tells why. The notes
  are written in the language of the company that owns the product and notify no
  one. Until then, the
  product shows that the validity has ended.
* A warning at the top of the product and product variant forms, seen whichever page
  is open, tells when the product has no assessment although its category has
  mandatory requirements, when the product category or its requirements have changed
  after the assessment was created, and when the validity of the assessment has
  ended. On the variant, Inventory users create the assessment from the warning; on
  the product, the warning opens the variant. When the product has several variants,
  the warning tells that one or more of them need an assessment and lists those
  variants.
* When the valid assessment is up to date, the warning tells when its overall result
  is Rejected or Requires Investigation.
* The Assessment Approved, Assessment Rejected and Assessment Requires Investigation
  filters of the product and variant lists show the products by the overall result
  of their valid assessment; a product with variants by the least favourable one.
* The Compliance Assessment Required filter of the product and variant lists shows
  the products that need an assessment: missing, outdated or ended. The status is
  computed when the list is searched.
* Assessment History lists every assessment of the product. Inventory > Reporting > Compliance
  Assessments lists the assessments of all products.
* The Compliance page warns when the product category has no mandatory requirements.
* A restored assessment keeps the end of validity set when it was archived; an
  Inventory administrator can change it on the assessment.
* Inventory users create, fill in and archive assessments. Other internal users can
  read them. Only Inventory administrators can restore an archived assessment.
* Duplicating a requirement or a result option gives the copy the code
  "<code> (copy)", as the code is unique.

Known issues / Roadmap
======================
* Requirements of a parent product category are not inherited by its subcategories.
* The Variants button of the product form opens the quick edit view of the variants,
  which has no Compliance page. Use the Compliance button of the product form.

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
