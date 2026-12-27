.. _Specification-Add:

=========================
Add a statement or a word
=========================

Steps
#####

1. Look for earlier decisions of the NIAC on the topic: on the `NIAC page
   <https://www.nexusformat.org/NIAC.html>`__ and in the notes of its meetings. Then
   open an issue with an example file, these decisions and the possible answers.
2. Check that it :ref:`needs a statement <Specification-NoStatement>`. Find the area,
   and look for statements on the same topic. Change one of them if you can, instead
   of adding an exception somewhere else. If it is decided, see
   :ref:`Specification-LifeCycle`.
3. Decide if it is a rule, a term or a mapping: see :doc:`statements`. If it fits
   more than one of these, split it.
4. Write a rule with one key word, in its first sentence. Start with the item that the
   rule is about. Write an exception in the rule itself. Say what is correct in a file,
   never what a validator or another program does, such as "gives a warning".
5. Write short sentences with plain words. Write cases, conditions and parts as a bullet
   list, if the list cannot become longer. Put one of them in each bullet, without
   overlap, and do not combine them with "and" or "or". Use each word in :doc:`../words`
   only with its fixed meaning, also outside the statements: it becomes a hyperlink. Do
   not use another word for the same thing. If you need a new word, see
   :ref:`Specification-NewWord`.
6. If you change a statement, also read the statements that use it, directly or through
   other statements: see "Used by".
7. For a rule about data files, add an example that follows it and one that breaks it,
   with the expected result for each item: see :ref:`Specification-Examples`. Check that
   the statement is so exact that a few lines of code can give this result. If there can
   be two answers, the statement is not ready. Write this code in
   ``dev_tools/nxspec/statements``, with the ID of the statement. The tests use it to
   check the expected result of each example.
8. Do not repeat or summarize a statement in other text: the text would not change with
   the statement. Refer to its ID, or show it with ``.. quote-statements:: <IDs>``.
9. Search the ID in the NeXus Specification and in the XSD files, and update what
   depends on it. If a part of an XSD file encodes the statement, cite the ID there:
   ``<statement>ID</statement>`` in ``<xs:appinfo>``, with the number or ``.draft``.
10. Run ``make test`` and ``make prepare html`` in your copy of the repository
    `nexusformat/definitions <https://github.com/nexusformat/definitions>`__.
11. Open a pull request. A new statement can be merged as a draft. For the vote,
    see :ref:`Specification-Vote`.

.. _Specification-NoStatement:

What needs no statement
#######################

Most requirements of NeXus are about one item of one NeXus class, such as the units of
one field. If an NXDL file can express such a requirement, the NXDL file is its only
source. The statements do not repeat what an NXDL file says.

A requirement of one NeXus class needs a statement in the area :doc:`convention
<../statements/convention>` only if NXDL has no word for it. Example: the length of the
attribute ``axes`` of ``NXdata`` depends on another item.

There are no statements about the grammar of NXDL: ``nxdl.xsd`` is its only source. A
statement that ``nxdl.xsd`` encodes says so in "Encoded by".

Choose the ID of a new statement
################################

To find the area, start with the questions in the table of the areas. If two areas
seem possible:

1. Split the statement until each part is about one thing.
2. ``data`` or ``storage``? If it limits which content a data file can have, it is
   ``data``, also if the reason is a file format. A statement on how a file
   format holds the content is ``storage``. It is a term or a mapping, never a rule:
   what is allowed is the same in each file format.
3. ``data`` or ``convention``? If it is true for each item of a kind, with any class,
   it is ``data``.
4. ``convention`` or ``check``? If it is true for one NeXus class or one attribute only,
   it is ``convention``.
5. ``language`` or ``nxdl``? If it is still true when another language replaces NXDL, it is
   ``language``.
6. ``language`` or ``check``? What a NeXus class can *say* is ``language``. What follows for
   a data file is ``check``.

If the statement says what the subject itself is, leave out the aspect. Otherwise:

- If an aspect in the table fits, use it. If not, choose a new one.
- If a term and a rule are about the same aspect, the rule adds a word to it. Example:
  the term :ref:`data.group.class` and the rule :ref:`data.group.class-presence`.
- Write a word from NeXus or NXDL in the same way: ``minOccurs`` becomes ``min-occurs``,
  and ``depends_on`` becomes ``depends-on``.

In the source of the manual, write the ID without a number: the build adds the number or
``.draft``. The build fails for an ID that does not fit this regular expression. Spaces
and new lines in it have no meaning:

.. id-format::

Write for the whole of NeXus
############################

A new meaning of a decided statement can make data files invalid, and it gives a new
number to all statements that use it. To add a statement is much easier. So write a
statement that stays correct when others are added. Later, there can also be statements
about copies of data, required items, data types, units, shapes, plots, positions and
other file formats. Before the NIAC decides, check that the statement stays correct with
these statements:

- *Other items*: is the answer the same for groups, fields and attributes?
  Then write one statement with the subject ``item``. If the answer differs, or can
  differ later, write one statement for each of them.
- *Lists*: do not write one statement with a list of cases that differ. Write one
  statement for each case. Example: :ref:`storage-hdf5.group.class` and
  :ref:`storage-hdf5.field.units` are not one list of properties.
- *Words*: is the meaning of each word also correct for the other items?
- *What is allowed*: if a statement allows or ignores something, files will use it. If a
  later rule forbids it, these files become invalid. So allow or ignore something only
  if NeXus can always permit it.

.. _Specification-NewWord:

Add a word
##########

1. Look in :doc:`../words` for a word with this meaning. If there is one, use it.
2. If a statement needs the word, choose one of these:

   - It is a word of a file format: write the name of the format before it, such as
     "HDF5 attribute".
   - Its meaning in normal English is exact enough: use it as a basic word. If it is a
     technical word, add it to the list of
     :ref:`basic words <Specification-BasicWords>`.
   - Its meaning in normal English is not exact enough: add a term that defines it.

3. If only the guide needs the word, explain it once in the guide, and mark it there
   with ``:word:``. Write its other forms after it: ``:word:`area, areas```.

Syntax
######

The pages are in ``manual/source/specification`` in this repository, and the syntax is
in ``dev_tools/ext/nxspec/__init__.py``. Example:

.. code-block:: rst

   .. rule:: data.group.class-presence

      <the statement>

      .. explanation::

         <why, or what follows from it>

      .. example::
         :highlight: 2

         entry:NXentry
           other:NXcollection

      .. example::

         entry:NXentry
           other  # undescribed, data.group.class-presence

In an example, you can leave out the result of an item that is described and breaks no
rule. The manual shows it. The web page highlights the lines to which the statement
applies, and marks their validity. In the box of a rule, these are the items that break
this rule. In other places, they are the items that break any rule. To highlight other
lines, for example in an example that follows the rule, give the option ``:highlight:``.
It has one or more line numbers. The first line of the example is 1.

If a page becomes too long, split it, and keep the IDs.

The option ``:related-votes:`` has earlier decisions of the NIAC about the topic of the
statement. Add them also if the statement differs from the decision. Write each one as
the year, a few words about the decision, and the web address: ``2020, types of links
<https://...>``. Use the web address of the vote, which is often a comment on GitHub. If
the vote has none, use that of the meeting notes. The vote about the statement itself is
not in the source: see :ref:`Specification-Vote`.

Do two statements contradict each other?
########################################

The build of the manual fails if:

- two terms, or a term and the guide, define the same word, or two statements have the
  same ID;
- terms use each other in a circle;
- a statement uses a word that only the guide explains: see :doc:`words`;
- an XSD file cites an ID that does not exist, or that is replaced;
- a statement about a meaning depends on how a file is written: see
  :ref:`Specification-Levels`;
- a rule that a file can break has no example that follows it, or none that breaks it.

These checks cannot find each contradiction. A reviewer thus also reads the other
statements on the same page, those that use the same words, and the examples.
