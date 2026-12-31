========================================
Introduction: how a data file is checked
========================================

This page checks an example of a data file with the rules of the NeXus Specification.
After it, you know:

- what a rule is, and what the result is if a part of a file breaks it;
- how NeXus describes what can be in a data file;
- which page you need next.

If a word has a dotted line, move the mouse over it to see its meaning, or click on it.

Two kinds of files
##################

- A *data file* holds the data of an experiment, for example an HDF5 file or a Zarr
  hierarchy. This is the file that you check against NeXus.
- An *NXDL file* defines one NeXus class, such as :ref:`NXentry`. A NeXus class
  describes what can be in a group: which groups, fields and attributes, and what they
  mean.

The example: a data file
########################

This is the content of a data file, written as text. It can be an HDF5 file or a file in
another format. Each line is one item:

- a *group*, such as ``sample:NXsample``: its name, a colon and its class. The class
  says what the group holds;
- a *field*, such as ``name = "water"``: its name and its value;
- an *attribute*, such as ``@default = "data"``: the character ``@``, its name and its
  value.

The items in a group are on the next lines, with more spaces at the start.

.. example::

   entry:NXentry
     @default = "data"
     @my_note = "test"  # undescribed, check.attribute.described
     title = "Water at room temperature"
     data:NXdata
     sample:NXsample
       name = "water"
       my_value = 5  # undescribed, check.field.described
     monitor:NXmonitr  # undescribed, check.group.base-class
       mode = "timer"  # ignored
     other  # undescribed, data.group.class-presence

The result of the check
#######################

The text after ``#`` is not in the file. It is the result of the check for the item on
that line: if NeXus describes the item, and the IDs of the rules that it breaks. On the
web page, a mark and a color show the lines that break a rule: see
:ref:`Specification-Examples`.

These items break a rule:

- the attribute ``my_note`` and the field ``my_value`` are undescribed;
- the group ``monitor`` has a typing error in its class: ``NXmonitr`` does not exist;
- the group ``other`` has no class.

These are the rules:

.. quote-statements::
   check.attribute.described check.field.described check.group.base-class
   data.group.class-presence

The key word of the rule, such as MUST or SHOULD, says if the item is invalid or only
not recommended:

.. quote-statements:: check.validity.invalid check.validity.not-recommended

The field ``mode`` is *ignored*: NeXus does not say what can be in a group with the
unknown class ``NXmonitr``. An ignored item is not judged, so it breaks no rule.

All items without an ID after ``#`` break no rule. If they are not ignored, they are
valid. This does not mean that the file is complete: the NeXus Specification does not
have rules yet about items that must be in a file. See :doc:`check`.

Follow one of the hyperlinks to a rule. You see the rule, its ID and an example that
breaks it. If the ID ends in ``.draft``, the NIAC has not approved the rule, and it does
not apply yet.

How NeXus describes an item
###########################

A base class has an NXDL file, which describes the content of a group with that class.
This is how to find if NeXus describes the group ``sample``:

1. ``sample`` is in ``entry``, and ``entry`` has the class ``NXentry``. So look in the
   NXDL file of ``NXentry``.
2. That file contains ``<group type="NXsample" />``. This is a NeXus group of type
   ``NXsample``. It gives no name, so it allows all names.
3. The class is the same and the name is allowed. So this NeXus group *matches*
   ``sample``, and ``sample`` is *described*: see :ref:`check.item.match` and
   :ref:`check.coverage.described`.

A field or an attribute has no class, so only the name must be allowed. The field
``name`` is in ``sample``, so look in the NXDL file of ``NXsample``. That file contains
``<field name="name">``, so ``name`` is described.

A NeXus class can extend another one. Then look also in the NXDL file of that class:
``NXsample`` extends ``NXcomponent``, which extends ``NXobject``. None of these files
has a field that allows the name ``my_value``, so ``my_value`` is undescribed.

The group ``other`` is also in ``entry``, but it has no class. So no NeXus group of
``NXentry`` matches it, and it is undescribed. :ref:`Specification-FindCoverage` says
when an item is ignored.

The example has no field ``definition``. If ``entry`` contains this field, and its value
is the name of an application definition such as :ref:`NXmx`, look also in the NXDL file
of that application definition: see :ref:`check.position.candidate`.

What to read next
#################

- You have a data file: read :doc:`check`.
- You have a question about NeXus: read :doc:`find`.
- You want to understand the statements: read :doc:`levels`, and then the pages after
  it.
