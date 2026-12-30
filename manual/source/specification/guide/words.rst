.. _Specification-Words:

==============
Kinds of words
==============

Some words in the NeXus Specification have an exact meaning, which can differ from
normal English. You do not have to learn them. If a word has a dotted line, move the
mouse over it to see its meaning. :doc:`../words` lists all of them.

Who decides what a word means?
##############################

There are five kinds of words. The difference is who decides the meaning:

.. list-table::
   :header-rows: 1
   :widths: 21 31 30 18

   * - Kind
     - Who decides the meaning
     - Examples
     - Dotted line
   * - :word:`defined word, defined words`
     - The :ref:`NIAC <NIAC>`: it votes on a statement that defines the word. Such a
       statement is a term
     - "item", "group", "valid"
     - yes
   * - key word
     - The standard BCP 14
     - "MUST", "SHOULD", "MAY"
     - yes
   * - word of a file format
     - The file format
     - "HDF5 attribute"
     - no
   * - :word:`basic word, basic words`
     - Normal English
     - "array", "contains", "text"
     - no
   * - :word:`guide word, guide words`
     - This guide
     - "area", "status", "term"
     - yes

Of these kinds, a rule, a term or a mapping only uses the first four. Guide words are
for the text around the statements: they help you to read, find and change statements.

A statement can also contain "NeXus", "BCP 14" or "HDF5". These are none of the five
kinds, because they only say which standard or file format it is. "NeXus" is always the
standard, and never the people who decide about it: these are the NIAC.

An example
##########

This rule and this mapping together have a word of each of the first four kinds:

.. quote-statements:: data.group.class-presence storage-hdf5.group.class

================ ======================= ==============================================
Word             Kind                    Its meaning
================ ======================= ==============================================
"group"          defined word            in the term :ref:`data.group`
"SHOULD"         key word                it is recommended
"HDF5 attribute" word of a file format   in the documentation of HDF5
"array"          basic word              as in normal English
================ ======================= ==============================================

The boxes also have the label "draft" or "decided". This is a guide word: it says
something about the statement, not about a file.

Words that look the same
########################

- "Attribute" is a defined word: a part of the content of a data file, in any file
  format. "HDF5 attribute" is a word of a file format: a part of an HDF5 file.
- "HDF5 file" is a defined word, because NeXus gives it a meaning: a data file in HDF5.
- The "class" of a group is a text in a data file, such as ``NXdetector``. The "NeXus
  class" with this name is in NeXus, and describes what such groups can contain. Both
  are defined words.
- The parts of an ID, such as ``class`` in ``language.class.base``, are codes and not
  words. This ``class`` means a NeXus class: see :doc:`ids`.

.. _Specification-BasicWords:

Basic words
###########

A term uses other words to define a word. Terms cannot define each other in a circle, so
some words have no term. Most of these are everyday words. The basic words in this list
are more technical, but have their usual meaning: "array", "contains", "data",
"dimensions", "directly", "elements", "file format", "part", "regular expression",
"release", "scalar", "string" and "text".
