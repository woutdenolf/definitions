.. _Specification-List:

==============
All statements
==============

To cite a statement outside this manual, use the address of its row in one of these
tables: the address of this page, ``#`` and the ID. Example:

.. code-block:: text

   https://manual.nexusformat.org/specification/statements.html#data.group.class.1

This address opens this page at the row of the statement. The ID in the row is a
hyperlink to the statement on its own page, with its examples. The address always leads
to a text with the same meaning. If the NIAC replaces the statement, the address opens
the old text in the last table. This is not so for an ID that ends in ``.draft``: that
text can change.

All statements and examples are also in the file `nxspec.json <../nxspec.json>`__:

- ``release`` is the release of NeXus. The file on this website can also have changes
  that are made after that release.
- ``replaced`` has the texts of the last table.
- ``format-version`` changes when a program that reads the file must change.

Rules
#####

.. list-of-statements:: rule

Terms
#####

.. list-of-statements:: term

Mappings
########

.. list-of-statements:: mapping

.. _Specification-Removed:

Replaced and removed statements
###############################

The NIAC approved these statements. Now, another statement replaces them, they are
removed, or there is a draft with another meaning. An ID with a number never gets
another meaning, so each of these IDs still shows its old text. "Uses" has the IDs of
the statements with the words in this text. "Replaced" has the vote, the last release
with this statement and the statement that replaces it.

.. list-of-replaced::
