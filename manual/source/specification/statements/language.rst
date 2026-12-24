========================================================
Area: ``language`` (how a NeXus class describes a group)
========================================================

How a NeXus class describes a group, for example with NeXus items. This does not depend
on the language of the NeXus definition. The area :doc:`nxdl <nxdl>` says how an NXDL
file writes it.

.. term:: language.class
   :related-votes:
      2024, inheritance of base classes
      <https://github.com/nexusformat/definitions/issues/1442#issuecomment-2381282900>
   :words: NeXus class, NeXus classes, NeXus definition, NeXus definitions, category, extend, extends

   A NeXus class describes what is in a group, such as the data of a detector. A NeXus
   definition defines one NeXus class. It has a category, which is base or application.

   A NeXus definition can extend one other NeXus definition, which means that it adds to
   what the other one says, or replaces parts of it.

   .. explanation::

      Another release of NeXus can have another NeXus definition of the same NeXus
      class: see :ref:`check.file.release`.

.. term:: language.item
   :words: NeXus item, NeXus items, NeXus group, NeXus groups, NeXus link, NeXus links, NeXus target

   A NeXus item is for only one of these: groups, fields or attributes. A NeXus
   definition contains it, directly or in another NeXus item. Two sorts of NeXus items
   have their own word:

   - A NeXus group is a NeXus item for groups.
   - A NeXus link is a NeXus item that points to another NeXus item for groups or
     fields. That other item is its NeXus target. The NeXus target can be missing.

   .. explanation::

      A NeXus link says that an item has the same data as the item that its NeXus target
      describes. The NeXus Specification does not say yet what this requires of a data
      file. The Specification only says which items match a
      NeXus link: see :ref:`check.item.match`.

.. term:: language.name
   :words: NeXus name, NeXus names

   A NeXus name is a text that is meant to identify a NeXus definition or a NeXus item.
   A NeXus definition and the NeXus class that it defines have the same NeXus name. A
   NeXus group can also have no NeXus name.

   .. explanation::

      An item in a data file has a "name", which is not a NeXus name. Example:
      :ref:`NXdata` has a NeXus item with the NeXus name ``DATA``. This NeXus item
      allows an item with the name ``counts``: see :ref:`language.item.allowed-names`.

.. rule:: language.name.length

   A NeXus name MUST have at most 63 characters.

   .. explanation::

      A NeXus class does not say in which file format its data is stored. So its NeXus
      names must be usable in every file format. Every file format can store a name of
      at most 63 characters.

.. rule:: language.class.name-pattern
   :related-votes:
      2004, use of NX in names
      <https://www.nexusformat.org/NIACDesign.html#base-classes-and-application-definition-general-rules>
      2020, list of reserved prefixes
      <https://github.com/nexusformat/NIAC/issues/49#issuecomment-707383223>

   The NeXus name of a NeXus definition MUST completely fit the regular expression
   ``^NX[a-zA-Z0-9_]+$``.

   .. explanation::

      So the name starts with ``NX`` and cannot contain a period. The NeXus name of a
      NeXus item can contain a period: see :ref:`language.item.name-pattern`.

.. rule:: language.item.name-pattern
   :related-votes:
      2020, names of groups and fields
      <https://github.com/nexusformat/definitions/pull/671#issuecomment-715476138>

   The NeXus name of a NeXus item MUST completely fit the regular expression
   ``^[a-zA-Z0-9_]([a-zA-Z0-9_.]*[a-zA-Z0-9_])?$``.

   .. explanation::

      A NeXus group can also have no NeXus name. The name of an item in a data file must
      fit the same regular expression: see :ref:`data.item.name-pattern`.

.. term:: language.group.type
   :words: type

   The type of a NeXus group is the NeXus name of a NeXus class.

   .. explanation::

      It says which class a group must have to match this NeXus group: see
      :ref:`check.item.match`.

.. term:: language.class.base
   :related-votes:
      2014, terms application definition and base class
      <https://www.nexusformat.org/NIAC2014_Meeting.html#thursday-afternoon>
   :words: base class, base classes

   A base class is a NeXus definition with the category base. The class of a group is a
   base class if it is equal to the NeXus name of a base class.

   .. explanation::

      A class without a NeXus definition, such as a typing error, is thus not a base
      class.

.. term:: language.class.application
   :related-votes:
      2014, terms application definition and base class
      <https://www.nexusformat.org/NIAC2014_Meeting.html#thursday-afternoon>
   :words: application definition, application definitions

   An application definition is a NeXus definition with the category application.

.. term:: language.item.allowed-names
   :related-votes:
      2024, names that a NeXus item allows
      <https://github.com/nexusformat/definitions/issues/1436#issuecomment-2380569070>
   :words: allows the name, pattern

   A NeXus item says which names an item can have, as one of these:

   - one name;
   - all names that fit a pattern;
   - all names.

   It allows the name of an item if this name is one of them. A pattern has fixed parts
   and free parts. A name fits the pattern if you can get it by replacing each free part
   by any characters or by nothing.

   .. explanation::

      About a NeXus item that allows all names, ``nxdl.xsd`` says "any name not already
      used in group". In this Specification, these words do not reserve the NeXus names
      of the other NeXus items: see the example at :ref:`check.item.match`.

.. term:: language.class.inheritance
   :related-votes:
      2024, inheritance of base classes
      <https://github.com/nexusformat/definitions/issues/1442#issuecomment-2381282900>
   :words: belongs to, belong to

   A NeXus item belongs to:

   - the NeXus definition that directly contains it;
   - the other NeXus item that directly contains it;
   - each NeXus definition that extends a NeXus definition to which it belongs.

   What belongs to a NeXus definition also belongs to the NeXus class that it defines.

   **One NeXus item in two definitions.** Here, D and E are NeXus definitions, and E
   extends D, directly or through other ones. Take one NeXus item in D and one in E. For
   the NeXus class that E defines, they are one NeXus item if both of these are true:

   - They are in the same place. This means one of these:

     - D directly contains the first item, and E directly contains the second.
     - The NeXus item that directly contains the first and the NeXus item that directly
       contains the second are one NeXus item.

   - They are one of these pairs:

     - two NeXus groups with the same type and the same NeXus name;
     - two NeXus groups with the same type and without a NeXus name;
     - two NeXus items for fields, with the same NeXus name;
     - two NeXus items for attributes, with the same NeXus name;
     - two NeXus links with the same NeXus name.

   What belongs to either of the two items belongs to the one NeXus item. D and E can
   say different things about this one item. Then only what E says counts. This changes
   nothing for the NeXus class that D defines, or for another NeXus class that extends
   D.

   .. explanation::

      Example: :ref:`NXcollection` extends :ref:`NXobject`, which contains a NeXus
      group of type ``NXdata``. This NeXus group thus belongs to ``NXcollection``.

      Example of one NeXus item: two NeXus definitions, one of which extends the other,
      both contain the NeXus group ``instrument`` of type ``NXinstrument``. These are
      one NeXus group. If both NeXus groups contain a NeXus item ``name`` for fields,
      these are also one NeXus item.

      Example of different statements about one item: a NeXus definition contains a
      NeXus link with the NeXus name ``data``. A NeXus definition that extends it
      contains a NeXus link with the same NeXus name and another NeXus target. These are
      one NeXus link. Only the other NeXus target counts.

      Each NeXus item says which names it allows: see
      :ref:`language.item.allowed-names`. So for the allowed names, always only E
      counts.

.. term:: language.class.ignore
   :related-votes:
      2010, NXcollection
      <https://www.nexusformat.org/NIACClasses.html#niac-decisions-on-nexus-classes>
   :words: ignores declared items, ignores extra groups, ignores extra fields, ignores extra attributes

   A base class can say these things about a group with this class:

   - It ignores declared items.
   - It ignores extra groups.
   - It ignores extra fields.
   - It ignores extra attributes.

   This is about a group whose class is this base class. It is not about a group whose
   class extends this base class.

   .. explanation::

      :ref:`check.position.declared` says which items are declared and which are extra.
      :ref:`check.coverage.ignored-by-class` says when items are ignored.
      :ref:`NXcollection` ignores declared items and all extra items:

      - ``NXcollection`` extends :ref:`NXobject`, which contains a NeXus group of type
        ``NXdata``. A group ``NXdata`` in an ``NXcollection`` is thus declared, and it
        is ignored.
      - The application definition :ref:`NXspe` says that its NeXus group ``NXSPE_info``
        of type ``NXcollection`` contains the field ``fixed_energy``. This tells people
        what to write in the file. The field is still ignored, so it cannot break a
        rule.

      The NeXus name ``NXcollection`` is a poor choice: "collection" does not say that
      the content is ignored. NeXus has had this class since 2010 and there are many
      files with it, so the NeXus name cannot change.

   .. example::
      :highlight: 3, 4, 5, 6, 7, 8

      entry:NXentry
        stuff:NXcollection
          scan:NXdata  # ignored
          holder:NXsample  # ignored
          notes  # ignored
          det:NXdetecor  # ignored
            x = 1  # ignored
          old_scan -> /entry/removed  # ignored

   .. example::
      :highlight: 4

      entry:NXentry
        definition = "NXspe"
        NXSPE_info:NXcollection
          fixed_energy = 25  # ignored

.. rule:: language.class.ignore-all

   A base class that ignores declared items, extra groups, extra fields and extra
   attributes MUST NOT contain NeXus items.

   .. explanation::

      Readers would think that these NeXus items are checked. The rule still allows the
      base class to extend a NeXus definition that contains NeXus items, as
      :ref:`NXcollection` extends :ref:`NXobject`.
