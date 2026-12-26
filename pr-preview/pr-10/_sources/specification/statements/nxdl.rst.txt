======================================================
Area: ``nxdl`` (how an NXDL file writes a NeXus class)
======================================================

See the area :doc:`model <model>` for what each part means.

.. term:: nxdl.file
   :words: NXDL, NXDL file, NXDL files

   NXDL is the NeXus Definition Language, in which NeXus definitions are written. It is
   based on XML, and ``nxdl.xsd`` has its grammar. An NXDL file is a file in this
   language. It holds one NeXus definition.

   .. explanation::

      Example: ``NXentry.nxdl.xml`` holds the NeXus definition of :ref:`NXentry`.

.. mapping:: nxdl.class.file

   These XML attributes of the root element of an NXDL file say:

   - ``name``: the NeXus name of the NeXus definition;
   - ``category``: the category of the NeXus definition;
   - ``extends``: the NeXus name of the NeXus definition that it extends. Without
     ``extends``, it extends no other one.

   The folder of the file has no effect.

   .. explanation::

      A NeXus definition in the folder ``contributed_definitions`` is thus a base class
      or an application definition, like the others.

.. mapping:: nxdl.item

   In an NXDL file, each XML element ``group``, ``field``, ``attribute`` or ``link`` is
   a NeXus item. If this XML element is directly in the root element, the NeXus
   definition directly contains the NeXus item. If it is directly in the XML element of
   another NeXus item, that NeXus item directly contains it. For a ``group`` in a
   ``choice``, see :ref:`nxdl.group.choice`.

   These XML attributes say:

   - ``name``: its NeXus name, but see :ref:`nxdl.group.choice`;
   - ``type`` of a ``group``: the type of the NeXus group;
   - ``target`` of a ``link``: the NeXus target of the NeXus link, as
     :ref:`nxdl.link.target` says.

.. mapping:: nxdl.group.choice

   Each ``group`` in the XML element ``choice`` is a NeXus group. Its NeXus name is the
   XML attribute ``name`` of the ``choice``. The NeXus definition or the NeXus item that
   has the ``choice`` in its XML element directly contains this NeXus group.

   .. explanation::

      The NXDL file of :ref:`NXdetector` has a ``choice`` with two NeXus groups: one of
      type ``NXoff_geometry`` and one of type ``NXcylindrical_geometry``. Both have the
      NeXus name ``pixel_shape``. In the example, the group ``my_shape`` has another
      name, so neither of them matches it.

   .. example::
      :highlight: 4, 6, 7

      entry:NXentry
        instrument:NXinstrument
          detector:NXdetector
            pixel_shape:NXcylindrical_geometry
          other_detector:NXdetector
            pixel_shape:NXoff_geometry
            my_shape:NXoff_geometry  # undescribed, check.group.described

.. mapping:: nxdl.link.target

   The XML attribute ``target`` of a ``link`` is a series of steps, with a ``/`` before
   each step. A step leads to a NeXus group or a NeXus item for fields, for which one of
   these is true:

   - its NeXus name is equal to the step;
   - its type is equal to the step;
   - its NeXus name, a ``:`` and its type are together equal to the step.

   A step never leads to a NeXus link. The NeXus definition in the same NXDL file
   directly contains the NeXus item of the first step. The NeXus item of each step
   directly contains that of the next step. The NeXus item of the last step is the NeXus
   target.

   If more than one series of NeXus items fits, the NeXus target is the one that is
   first in the NXDL file. If none fits, the NeXus link has no NeXus target.

   .. explanation::

      Example: ``/NXentry/NXinstrument/detector:NXdetector/data``.

      Only the NXDL file with the ``link`` counts to find the NeXus target, not the
      NeXus definitions that it extends.

.. mapping:: nxdl.item.name-type
   :related-votes:
      2024, names that a NeXus item allows
      <https://github.com/nexusformat/definitions/issues/1436#issuecomment-2380569070>

   The XML attribute ``nameType`` says which names a NeXus item allows:

   - ``specified``: it allows the name that is equal to its own NeXus name.
   - ``partial``: its own NeXus name is a pattern in which each sequence of capital
     letters is a free part. It allows the name of an item that fits this pattern.
   - ``any``: it allows all names.

   Without ``nameType``, the NeXus item allows the same names as with:

   - ``any`` for a NeXus group without a NeXus name;
   - ``specified`` for another NeXus item.

   .. explanation::

      ``nxdl.xsd`` declares the default ``specified``, and says in its text that a NeXus
      group without a NeXus name is different. An XML parser that fills in the defaults
      of ``nxdl.xsd`` does not know this.

.. mapping:: nxdl.class.ignore

   What a base class ignores is in the XML attributes of the root element of its own
   NXDL file:

   - It ignores declared items if ``ignoreDeclared`` is true.
   - It ignores extra groups if ``ignoreExtraGroups`` is true.
   - It ignores extra fields if ``ignoreExtraFields`` is true.
   - It ignores extra attributes if ``ignoreExtraAttributes`` is true.

   An XML attribute that is missing is not true.
