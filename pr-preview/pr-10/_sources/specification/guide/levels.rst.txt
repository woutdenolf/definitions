.. _Specification-Levels:

=============================
What the statements are about
=============================

Three levels: data, NeXus classes and language
##############################################

The :word:`level, levels` of a statement says what it is about. The three levels are
*Data*, *NeXus classes* and *Language*. Each level describes the one before it. On each
level, a statement is about a meaning or about how a file writes it. The names in the
figure with ``.*`` are areas: see :doc:`ids`.

.. figure:: figures/levels.svg
   :alt: The levels Data, NeXus classes and Language, each with a meaning and a written
         form. Each level describes the one above it. The mappings connect the two.

NeXus describes the content of data files, and it uses all three levels for this. The
NeXus classes are its core: they say what the data in a group means. The other two
levels support them.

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

Syntax and semantics
####################

NeXus defines two languages: the language of data files and the language of NeXus classes.
A language has a syntax and semantics. The syntax says what you may write. It has a
vocabulary, a grammar and a written form. The grammar says what is correct. The semantics
say what something means.

.. list-table::
   :header-rows: 1
   :stub-columns: 1
   :widths: 20 40 40

   * -
     - Data files
     - NeXus classes
   * - Syntax: vocabulary
     - The terms of ``data.*``, and the names and classes that NeXus classes define.
     - The terms of ``language.*``.
   * - Syntax: grammar
     - The rules of ``data.*`` and ``convention.*``, and what NeXus classes require.
     - The rules of ``language.*``.
   * - Syntax: written form
     - ``storage-*.*``
     - ``nxdl.*``
   * - Semantics
     - What the data means.
     - Which data files a NeXus class allows (``check.*``), and what their data means.

The NeXus Specification does not yet define what data means. A definition of semantics
has two parts (D. Harel and B. Rumpe, https://doi.org/10.1109/MC.2004.172):

- A *semantic domain*: the kinds of things that data can mean, such as a physical
  quantity, a position or an axis of a plot.
- A *semantic mapping*: which of these things each part of a data file means.

Today, the documentation of each NeXus class says this in normal English. The data types
and unit categories of NXDL, such as ``NX_ENERGY``, are a small part of a semantic
domain. No statement covers them yet.

The `NeXusOntology <https://github.com/nexusformat/NeXusOntology>`__ translates the NXDL
files into an ontology in the language OWL. It gives each field an identifier, to which
other vocabularies can refer. The meaning of a field stays the text of its documentation,
so the ontology does not define what data means.

So a NeXus class extends the language of data files. What the class requires adds to the
grammar. What the class documents adds to the semantics. For example, a field ``energy``
can have the unit keV and hold wavelengths. Such a file can be correct, but its data
does not mean what :ref:`NXmonochromator` says.

A meaning and how a file writes it
##################################

A statement about a meaning never depends on how a file writes it. So:

- For a new file format, NeXus only needs new statements on how that format stores the
  data.
- If another language replaces NXDL, only the statements about NXDL change.
