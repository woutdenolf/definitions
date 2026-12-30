.. _Specification-Areas:

==========================
How to read a statement ID
==========================

The :word:`ID, IDs` of a statement is a short text with which you can cite it. It says
what the statement is about, in the form ``area.subject.aspect.number``.

This table shows the parts of ``data.group.class.1``:

========================== ========================================== =========== ==========================
Part                       It says                                    Example     Meaning of the example
========================== ========================================== =========== ==========================
:word:`area, areas`        which question the statement answers       ``data``    What can a data file hold?
:word:`subject, subjects`  what the statement is about                ``group``   the groups in a data file
:word:`aspect, aspects`    what the statement tells about the subject ``class``   the class of a group
:label:`number`            which approved text it is                  ``1``       the first one
========================== ========================================== =========== ==========================

An ID with a number never gets another meaning. The ID has ``draft`` instead of a number
if the NIAC did not approve the present meaning, and the text can then change: see
:ref:`Specification-LifeCycle`.

If the statement says what the subject itself is, the ID has no aspect:
:ref:`data.group` says what a group is, and :ref:`storage-hdf5.item` says what the
items are in an HDF5 file.

Only the dots separate the parts: a part has only lower-case letters, digits and
hyphens.

Areas
#####

The area gives the level and the page of the statement:

.. list-table::
   :header-rows: 1
   :widths: 20 32 22 26

   * - Area
     - Question
     - Level
     - Page
   * - :label:`data`
     - What can a data file hold?
     - Data, meaning
     - :doc:`data <../statements/data>`
   * - :label:`storage-<format>`
     - How does a file format, such as HDF5, store the content?
     - Data, written as
     - :doc:`storage <../statements/storage/index>`
   * - :label:`convention`
     - Which rules does a NeXus class give only in its text?
     - NeXus classes, meaning
     - :doc:`convention <../statements/convention>`
   * - :label:`language`
     - How does a NeXus class describe a group?
     - Language, meaning
     - :doc:`language <../statements/language>`
   * - :label:`nxdl`
     - How does an NXDL file write a NeXus class?
     - Language, written as
     - :doc:`nxdl <../statements/nxdl>`
   * - :label:`check`
     - Is a data file correct?
     - Data and NeXus classes, meaning
     - :doc:`check <../statements/check>`

Subjects
########

The last three subjects are what the steps of the check find, in the area :doc:`check
<../statements/check>`:

=================== =========================================== ===================================
Subject             The statement is about                      In the areas
=================== =========================================== ===================================
:label:`file`       the whole file                              all, except ``language`` and
                                                                ``convention``
:label:`root`       the root group                              ``data``, ``storage``
:label:`name`       a NeXus name                                ``language``
:label:`class`      a whole NeXus class                         ``language``, ``nxdl``
:label:`item`       more than one kind of item                  all, except ``convention``
:label:`group`      groups                                      all, except ``convention``
:label:`field`      fields                                      all, except ``convention``
:label:`attribute`  attributes                                  all, except ``convention``
:label:`link`       NeXus links                                 ``nxdl``
:label:`coverage`   the coverage of an item                     ``check``
:label:`position`   the NeXus items that can describe an item   ``check``
:label:`validity`   the validity of an item or a file           ``check``
=================== =========================================== ===================================

A rule that is only about the root group has the subject ``root``. The rules with the
subject ``group`` are about all groups except the root group.

In ``data``, ``check`` and the areas of the file formats, the subjects ``file`` to
``attribute`` are a data file or a part of it. In ``convention``, the subject is a NeXus
class in lower case, such as ``nxdata``, or a field or attribute that several classes
use, such as ``default``. In ``language`` and ``nxdl``, it is in a NeXus class:
``group`` is a NeXus group.

Aspects
#######

More than one statement can have the same aspect, for different subjects or areas.
The aspects ``class`` and ``name`` are the class of a group and the name of an item, but
the subjects ``class`` and ``name`` are a NeXus class and a NeXus name. These are the
aspects that more than one statement has:

====================== =================================================================
Aspect                 The statement is about
====================== =================================================================
:label:`.application`  the application definition
:label:`.class`        the class
:label:`.described`    when an item is described, or if it must or should be
:label:`.file`         a file as a whole
:label:`.ignore`       what a base class can ignore
:label:`.items`        what an item must not contain
:label:`.location`     the locations of a group or a field
:label:`.name`         the name
:label:`.name-pattern` the characters in a name
:label:`.type`         the type of a NeXus group, or the data type of a field
:label:`.units`        the units of a field
====================== =================================================================
