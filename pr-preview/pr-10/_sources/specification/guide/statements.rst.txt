.. _Specification-Reading:

=========================
Rules, terms and mappings
=========================

A :word:`statement, statements` has an ID and a status.

There are three kinds:

.. list-table::
   :header-rows: 1
   :widths: 16 44 40

   * - Kind
     - What it says
     - How to recognize it
   * - rule
     - what is correct
     - It has exactly one key word, such as MUST.
   * - :word:`term, terms`
     - what a word means
     - It defines one or more words.
   * - :word:`mapping, mappings`
     - how a file writes something that a term defines
     - It has no key word and defines no word. It is in the area ``nxdl`` or in the
       area of a file format.

Here is one of each. They are all about the class of a group:

.. quote-statements::
   data.group.class-presence data.group.class storage-hdf5.group.class

Only a rule can be broken. Without the term, you do not know what the rule is about.
Without the mapping, you do not know where to find the class in an HDF5 file.

Key words
#########

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY have the meaning of `BCP 14
<https://www.rfc-editor.org/info/bcp14>`__, when they are in capitals. In short:

- :label:`MUST`: it is required.
- :label:`MUST NOT`: it is forbidden.
- :label:`SHOULD`: it is recommended. There can be good reasons not to do it.
- :label:`SHOULD NOT`: it is not recommended. There can be good reasons to do it.
- :label:`MAY`: it is allowed. A file cannot break a rule with MAY.

What must follow the rules
##########################

- *Data files*: the files with data that you check against NeXus, in any file format,
  such as HDF5 or Zarr. These rules are only for items that are not ignored.
- *NeXus itself*, such as the NeXus names of NeXus classes: these are the rules in the
  area ``language``. A data file cannot break them.

The rules say what is correct. They do not say what the user of a validator or
another program sees, such as messages or errors.

The box of a statement
######################

Each statement is in a box. The labels at the top say if it is a rule, a term or a
mapping, and its status. If it is a term, the words that it defines are after "Defines".
If data files must follow it, the items that it is for are after "For".
The text under the labels is the statement. Only this text is normative, if the NIAC
approved it. Open "Details" in the box to see:

- *ID*: the heading of the statement. It is a hyperlink to the address to use when you
  cite the statement.
- *Earlier*: the earlier texts with the same topic, which had another meaning.
- *Decision*: the hyperlink to the vote of the NIAC on this statement. A draft has none.
- *Related votes*: hyperlinks to votes and other decisions of the NIAC on the same
  topic. The statement can differ from them.
- *Encoded by*: the parts of ``nxdl.xsd`` or ``nxdlTypes.xsd`` that cite the statement.
- *Uses*: the statements with the defined words in this one, and those that it cites.
- *Used by*: the opposite, the statements that use this one.

In the whole NeXus Specification, a dotted line marks a hyperlink to the meaning of a
word, to a statement or to a NeXus class. In the text, a word is a hyperlink at its
first use in each statement and in each section. In the heading of a statement, a dotted
line marks a hyperlink to this guide. Move the mouse over it to see the text, or click
on it. See :doc:`words`.

Status
######

The :word:`status` of a statement says if the NIAC approved it:

- :word:`draft, drafts`: the :ref:`NIAC <NIAC>` has not approved this text. It does not
  apply, and it can change. The ID ends in ``.draft``.
- :word:`decided`: the NIAC approved it with the vote in *Decision*. It applies from the
  first release after this vote. The ID ends in a number, and never gets another
  meaning: see :ref:`Specification-LifeCycle`.
  If an NXDL file or another chapter of this manual disagrees with it, see
  :ref:`Specification-Using`.
