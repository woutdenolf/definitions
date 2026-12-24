.. _Specification:

===========================
NeXus Specification (draft)
===========================

NeXus is a standard for files with scientific data. It says what the parts of a data
file are called, how to combine them and what they mean. It is published in releases. A
committee, the :ref:`NIAC <NIAC>`, decides what is in it.

This part of the manual, with all its pages, is called the "NeXus Specification". It is
a draft. It proposes exact *statements* about NeXus: what is correct (rules), what words
mean (terms), and how files write this (mappings). Each statement has an ID, so that a
validator, an :ref:`XSD file <NXDL>` of NeXus or another document can cite it. A program
can read all statements and examples in the file `nxspec.json <../nxspec.json>`__.

Until the NIAC approves a statement, it is a *draft*, and its ID ends in ``.draft``.
When the NIAC approves it, it gets a number, such as ``data.group.class.1``. It
applies from the next release of NeXus. If its meaning changes later, it gets the next
number: see :ref:`Specification-LifeCycle`.

The NeXus Specification currently does not cover all of NeXus. For a topic without a
decided statement, the other chapters of this manual and the NXDL files apply. If a text
disagrees with a decided statement, see :ref:`Specification-Using`. When the
statements cover all of NeXus, the proposal is to remove the rules in the other
chapters.

.. _Specification-Normative:

.. important::

   Only the text of an approved statement is :word:`normative`: it says what is
   correct. All other text in the NeXus Specification only helps to understand the
   statements. If it disagrees with a statement, the statement is correct.

.. toctree::
   :caption: If you are new here
   :maxdepth: 1

   guide/start

.. toctree::
   :caption: How to use the statements
   :maxdepth: 1

   guide/check
   guide/find

.. toctree::
   :caption: How to read the statements
   :maxdepth: 1

   guide/levels
   guide/statements
   guide/examples
   guide/words
   guide/ids

.. toctree::
   :caption: The statements: one page for each area
   :maxdepth: 1

   statements/data
   statements/storage/index
   statements/convention
   statements/language
   statements/nxdl
   statements/check

.. toctree::
   :caption: Lists
   :maxdepth: 1

   statements
   words

.. toctree::
   :caption: How to change the statements
   :maxdepth: 1

   guide/add
   guide/change

.. toctree::
   :caption: Background
   :maxdepth: 1

   guide/design
