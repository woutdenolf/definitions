.. _Specification-Examples:

======================================
How to read the example of a statement
======================================

A statement can have examples. They are in the box of the statement: see
:ref:`data.group.class-presence`, for example. Each example shows the content of a
data file as text. In the box of a rule, the title says if the example follows this rule
or breaks it. An example can omit items that a NeXus class requires.

Each line is one item on one path. The items in a group, and the attributes of a group
or field, are on the next lines, with more spaces at the start. An example can also put
lines below a field or an attribute, to show what a file must not have there. The
syntax is:

====================== ==========================================================
Line                   Meaning
====================== ==========================================================
``entry:NXentry``      a group with a class
``notes``              a group without a class
``:NXdata``            a group without a name
``= 5``                a field without a name
``@ = 5``              an attribute without a name
``"":NXdata``          a group with an empty name
``"" = 5``             a field with an empty name
``@"" = 5``            an attribute with an empty name
``x = [1, 2]``         a field
``@default = "data"``  an attribute of the group or field that contains it
``x -> /entry/y``      another location of the group or field ``/entry/y``
``/:NXroot``           the root group. This line is optional
``/:NXroot``, again    another root group
``@NX_class = 5``      the class as the file stores it, to show a wrong value
====================== ==========================================================

If ``/entry/y`` does not exist, ``x -> /entry/y`` is a missing item.

Below another location or an attribute ``default``, lines with more spaces at the start
show what is in this group, or the last group of ``default``. They are not other items
in the file, but they have their own result, because this is another path to the same
item: see :ref:`Specification-Path`. If an example does not have these lines, no item on
these paths breaks a rule.

The text after ``#`` is not in the file. It is the expected result for the item on that
line: first its coverage, which is described, undescribed or ignored, and then the IDs
of the rules that it breaks. An item without an ID breaks no rule.

The key words of these rules give the validity of the item:

.. quote-statements::
   check.validity.invalid check.validity.not-recommended check.validity.valid

On the web page, the name of an item is a hyperlink to its validity, or to the term
"ignored". Its class is a hyperlink to the NeXus class. Look first at the lines with a
colored background: the example is about these lines. Their mark at the start shows the
validity. An ignored item has no mark.

=========================== =========================
Mark                        Validity
=========================== =========================
red, a cross                invalid
orange, an exclamation mark valid but not recommended
green, a check mark         valid
=========================== =========================

If the title names a file format, the example is only for that format. All examples are
in `nxspec.json <../../nxspec.json>`__ (see :doc:`../statements`), so that a validator
can use them as tests.
