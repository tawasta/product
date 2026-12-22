.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

==========================
Product Materials: Version
==========================

Adds a manually maintained version number (001-999) and its validity date to the
compliance information of product material compositions.

Configuration
=============
\-

Usage
=====

* The Version and Version Valid From fields are in the compliance section of the
  material composition form and of the material and packaging material rows of the
  product variant. The material composition list shows them, but they are changed in
  the form.
* A new row starts from version 001. The version is a three-digit number, and a
  shorter number is filled with zeros in the form: 2 becomes 002.
* Increase the version by one only when the part changes so that the previous and
  the new version must be told apart:

  * the material or its grade changes
  * the structure, layers, dimensions or weight change
  * a property that affects the recycling, waste or PPWR classification changes
  * the compliance changes, e.g. there is new evidence

* The validity date is mandatory from version 002 onwards and can be in the future.
* Describe in the notes of the row what changed and from which date the new version
  is in use.
* Changes of the version and the date are logged in the chatter of the material
  composition.

Known issues / Roadmap
======================

* A row has one version at a time. A version with a future date replaces the
  previous version immediately, and the previous version is seen in the chatter.
* The version is not increased automatically, and skipping a number is not blocked.
* Imported versions must already have three digits.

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
