.. _Specification-Levels:

=========================================
Levels, vocabulary, grammar and semantics
=========================================

The levels: Data, NeXus classes and Language
############################################

The :word:`level, levels` of a statement says what it is about. The three levels are
*Data*, *NeXus classes* and *Language*. Each level describes the one before it.

- *Data*: what a data file holds.
- *NeXus classes*: what each NeXus class says.
- *Language*: what a NeXus class can say.

NeXus describes the content of data files, and it uses all three levels for this. The
NeXus classes are its core: they say what the data in a group means. The other two
levels support them: *Data* says what the parts of each data file are, and *Language*
says how a NeXus class can describe a group.

In a conversation, the word "group" can be about each level. This table shows it for a
group with the name ``notes``:

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * - Level
     - Meaning
     - Written as
   * - *Data*
     - The file has a group ``/entry/notes`` with the class :ref:`NXnote`.
     - In HDF5: an HDF5 group with the HDF5 attribute ``NX_class``.
   * - *NeXus classes*
     - :ref:`NXentry` describes a group :ref:`notes </NXentry/notes-group>` of type
       :ref:`NXnote`.
     - In ``NXentry.nxdl.xml``: ``<group name="notes" type="NXnote">``.
   * - *Language*
     - A NeXus class can describe groups.
     - In NXDL: the XML element ``group``, which ``nxdl.xsd`` declares.

To avoid confusion, the statements use different words for the parts of a data file and
for what NeXus says about them:

- An "item" is a part of a data file: a group, a field, an attribute or a missing item.
  A "NeXus item" is a part of a NeXus class, and describes items. So a "NeXus group"
  describes groups.
- A "class" is a text in a data file, such as ``NXdetector``, that says what one group
  contains. A "NeXus class" is what NeXus says about the groups with this class.

In the table, ``/entry/notes`` is a group. What :ref:`NXentry` says about ``notes`` is a
NeXus group.

A meaning and how a file writes it
##################################

The table above separates the *meaning* from how a file writes it. Each statement is
about one of the two, and its area shows which one: see :doc:`ids`. A statement about a
meaning never depends on how a file writes it. So:

- For a new file format, NeXus only needs new statements on how that format stores the
  data.
- If another language replaces NXDL, only the statements about NXDL change.

.. _Specification-Semantics:

Vocabulary, grammar and semantics
#################################

To write a data file or a NeXus class, you need three things: a vocabulary (which words
there are), a grammar (how you can combine them) and semantics (what they mean). NeXus
has its own words, and a file format or NXDL has other words for the same things. So
these tables have a column for each. For the areas, such as ``content``, see :doc:`ids`.

For a data file, which is on the level *Data*:

.. list-table::
   :header-rows: 1
   :widths: 16 44 40

   * -
     - In the words of NeXus
     - In the words of a file format
   * - Vocabulary
     - the terms in the area ``content``, such as "group"; the NeXus names in the NeXus
       classes, such as :ref:`NXdetector`
     - the documentation of the file format, for example of an "HDF5 attribute"
   * - Grammar
     - the rules in the areas ``content``, ``convention`` and ``check``; what the NeXus
       classes require
     - the documentation of the file format
   * - Semantics
     - the terms in the area ``content``; the documentation of the NeXus classes
     - the mappings in the area ``storage-<format>``, which give the NeXus words for it

For a NeXus class, with what the level *Language* says:

.. list-table::
   :header-rows: 1
   :widths: 16 44 40

   * -
     - In the words of NeXus
     - In the words of NXDL
   * - Vocabulary
     - the terms in the area ``model``, such as "NeXus group"
     - ``nxdl.xsd``, for example the XML element ``group``
   * - Grammar
     - the terms and the rules in the area ``model``
     - ``nxdl.xsd``
   * - Semantics
     - the terms in the area ``model``
     - the mappings in the area ``nxdl``, which give the NeXus words for it

The table for a data file shows how the levels depend on each other: a NeXus class gives
a data file a part of its vocabulary, grammar and semantics.
