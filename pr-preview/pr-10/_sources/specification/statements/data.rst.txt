==========================================
Area: ``data`` (what a data file can hold)
==========================================

What a data file can hold, in any file format.

Terms
#####

.. term:: data.file
   :words: data file, data files

   A data file holds data in one file format. It can be more than one file on disk.

   .. explanation::

      Example: a Zarr hierarchy can be a directory with many files. It is one data file.

.. term:: data.group
   :words: group, groups

   A group is a part of a data file that can contain other parts. It has no value.

.. term:: data.field
   :words: field, fields

   A field is a part of a data file for which both of these are true:

   - it has a value;
   - another part directly contains it.

.. term:: data.attribute
   :words: attribute, attributes

   An attribute is a part of a data file that is attached to one group, field or
   attribute. It has a value.

.. term:: data.item.name
   :words: name, names

   A name is a text that is meant to identify a group, a field or an attribute in a data
   file. The text can be empty.

.. term:: data.item.location
   :related-votes:
      2020, types of links
      <https://github.com/nexusformat/NIAC/issues/77#issuecomment-716643766>
   :words: location, locations

   A location of a group or a field is a group that directly contains it, together with
   the name that it has there. A group or a field can have more than one location. A
   location can also be in another data file. It is the same group or field in each
   location. Only its name can be different from one location to another.

   .. explanation::

      Example: a field with the data of a detector can have a second location in a group
      :ref:`NXdata`, to plot it. It is still one field. HDF5 can store this with an HDF5
      link: see :ref:`storage-hdf5.item.location`.

      A copy of a field is another field. The NeXus Specification does not say yet how a
      data file can say that two fields have the same data.

.. term:: data.item.missing
   :words: missing item, missing items

   A data file can say that a group contains a group or a field with a certain name,
   while this group or field does not exist. Such a name in a group is a missing item.
   The group directly contains the missing item. A missing item has a name, but nothing
   else.

   .. explanation::

      Example: an HDF5 external link to a file that somebody deleted.

.. term:: data.item.value
   :words: value, values

   A value is one element of data, such as a number or a text, or an array of such
   elements.

   .. explanation::

      A field or an attribute has a value. The class of a group is a text too, but it is
      a property of the group, not a value.

.. term:: data.item.data-type
   :words: data type, data types

   The data type of a value says what its elements are, such as whole numbers or text.

.. term:: data.item.shape
   :words: shape, shapes

   The shape of a value is the number of elements in each of its dimensions. A value
   that is one element has no dimensions.

.. term:: data.field.units
   :related-votes:
      2003, units of measurement
      <https://www.nexusformat.org/NIACDesign.html#general-rules>
   :words: units

   The units of a field are the units of measurement of its value.

   .. explanation::

      Example: ``mm``.

.. term:: data.file.content
   :words: content

   The content of a data file is:

   - the root group and its properties;
   - all items below the root group, and their properties;
   - the locations of these groups and fields.

   .. explanation::

      The content does not depend on the file format: files in different file formats
      can have the same content.

.. term:: data.item
   :words: item, items

   An item is a group, a field, an attribute or a missing item in a data file.

.. term:: data.item.properties
   :words: property, properties

   The properties of an item are:

   - for a group: its name in each location, and its class;
   - for a field: its name in each location, and its data type, shape, value and units;
   - for an attribute: its name, data type, shape and value;
   - for a missing item: its name.

   A property is not an attribute. This is also true if a file format stores the
   property in an attribute of that format.

   .. explanation::

      Example: HDF5 stores the class of a group as the HDF5 attribute ``NX_class``. For
      NeXus, it is a property of the group. An attribute is a separate item, such as
      ``default``. For each file format, a statement says which attributes of that
      format do not count as attributes here: see :ref:`storage-hdf5.attribute`.

.. term:: data.root
   :words: root group

   A root group is a group with which a data file starts. Only a root group can be
   without a location.

.. term:: data.item.below
   :words: below

   An item is below a group in these cases only:

   - the group directly contains the item;
   - the item is an attribute of the group;
   - the item is an attribute of a field that the group directly contains;
   - the item is below another group that the group directly contains.

   .. explanation::

      In the example, the highlighted items are below the group ``instrument``. The
      group ``data`` has a second location there, with the name ``my_data``. So its
      field ``x`` is also below ``instrument``.

   .. example::
      :highlight: 3, 4, 5, 6, 7

      entry:NXentry
        instrument:NXinstrument
          detector:NXdetector
            data = [1, 2]
              @long_name = "Detector counts"
          my_data -> /entry/data
            x = [1, 2]
        data:NXdata
          x = [1, 2]

Groups
######

.. term:: data.group.class
   :words: class, classes

   The class of a group is a text that is meant to say what the group contains. Any text
   is possible.

   .. explanation::

      So a typing error, such as ``NXsampel``, is also a class. The rule
      :ref:`check.group.base-class` says that a group with such a class is invalid. A
      class is only a text, such as ``NXsample``. What NeXus says about ``NXsample`` is
      a NeXus class.

.. rule:: data.group.class-presence

   A group that is not the root group SHOULD have a class.

   .. explanation::

      A group without a class matches no NeXus item. So the group is undescribed, if it
      is not ignored: see :ref:`check.item.match`.

      Nothing says what can be in a group without a class. So all items in it are
      ignored, except on a default path: see :ref:`check.coverage.ignored`.

   .. example::
      :highlight: 2

      entry:NXentry
        my_notes:NXcollection
          temperature = 20  # ignored
          scan:NXdata  # ignored

   .. example::

      entry:NXentry
        my_notes  # undescribed, data.group.class-presence
          temperature = 20  # ignored
          scan:NXdata  # ignored

Names of items
##############

.. rule:: data.item.name-presence

   An item that is not the root group SHOULD have a name.

   .. explanation::

      An item without a name is rare: many file formats, such as HDF5, cannot store one.
      An empty name is a name: it breaks :ref:`data.item.name-pattern`, not this
      rule.

   .. example::
      :highlight: 2, 3, 4

      entry:NXentry
        data:NXdata
          x = [1, 2]
          @signal = "x"

   .. example::

      entry:NXentry
        :NXdata  # undescribed, data.item.name-presence
        = 5  # undescribed, data.item.name-presence, check.field.described
          @my_note = "test"  # ignored
        @ = 5  # undescribed, data.item.name-presence, check.attribute.described

.. rule:: data.item.name-pattern
   :related-votes:
      2020, names of groups and fields
      <https://github.com/nexusformat/definitions/pull/671#issuecomment-715476138>

   An item that has a name and is not the root group MUST have a name that completely
   fits the regular expression ``^[a-zA-Z0-9_]([a-zA-Z0-9_.]*[a-zA-Z0-9_])?$``.

   .. explanation::

      The same regular expression is in :ref:`Data Rules <validItemName>`. An empty name
      does not fit it, and neither does a name with a new line at its end. Some file
      formats can store an empty name: see :doc:`storage <storage/index>`.

   .. example::
      :highlight: 2, 3, 4

      entry:NXentry
        my_group:NXdata
          my_signal = [1, 2]
          @my_axis_indices = 0

   .. example::

      entry:NXentry
        my-group:NXdata  # data.item.name-pattern
          my-signal = [1, 2]  # data.item.name-pattern
          @my-axis_indices = 0  # data.item.name-pattern

   .. example::

      entry:NXentry
        "":NXdata  # data.item.name-pattern
          "" = [1, 2]  # data.item.name-pattern
        @"" = 5  # undescribed, data.item.name-pattern, check.attribute.described

.. rule:: data.item.name-length

   An item that has a name and is not the root group SHOULD have a name of at most 63
   characters.

   .. explanation::

      Every file format can store a name of at most 63 characters. HDF4 and some
      software can cut or refuse a longer name. So in a data file, a longer name is
      valid but not recommended. A NeXus name cannot be longer: see
      :ref:`language.name.length`.

   .. example::
      :highlight: 1

      tomography_of_sample_12:NXentry

   .. example::

      tomography_of_the_first_sample_with_very_high_resolution_part_12:NXentry  # data.item.name-length

.. rule:: data.item.name-unique

   An item that has a name MUST NOT have the same name as another item of its parent.
   There is one exception: an attribute can have the same name as an item that is not an
   attribute.

   .. explanation::

      A path leads to an item by the names on it. A NeXus link and the attribute
      ``default`` also use names. So a name must lead to one item only. A field and an
      attribute of the same group can have the same name, because a path shows with an
      ``@`` that a name is the name of an attribute. Some file formats can store two
      items with the same name: see :doc:`storage <storage/index>`.

   .. example::

      entry:NXentry
        @title = 1  # undescribed, check.attribute.described
        title = "first"

   .. example::
      :highlight: 2, 3

      entry:NXentry
        title = "first"  # data.item.name-unique
        title = "second"  # data.item.name-unique

.. rule:: data.attribute.reserved-prefix
   :related-votes:
      2020, reserved prefixes
      <https://github.com/nexusformat/NIAC/issues/49#issuecomment-707383140>
      2020, list of reserved prefixes
      <https://github.com/nexusformat/NIAC/issues/49#issuecomment-707383223>

   An attribute SHOULD NOT have a name that starts with ``NX_``.

   .. explanation::

      This prefix is :ref:`reserved for NeXus <reserved_prefixes>`. A file format can
      use a name with this prefix to store a property. Example: HDF5 stores the class of
      a group in ``NX_class``. So on a group, ``NX_class`` is not an attribute, and it
      does not break this rule. A field has no class. So ``NX_class`` on a field is an
      attribute, and it breaks this rule.

   .. example::
      :highlight: 5

      entry:NXentry
        instrument:NXinstrument
          detector:NXdetector
            data = [1, 2]
              @long_name = "Detector counts"

   .. example::

      entry:NXentry
        instrument:NXinstrument
          detector:NXdetector
            data = [1, 2]
              @NX_class = "SDS"  # undescribed, data.attribute.reserved-prefix, check.attribute.described

Missing items
#############

.. rule:: data.field.items

   A field MUST NOT contain a group or a field.

   .. explanation::

      Something that has a value and contains other things is a field, not a group. So
      this rule applies to it.

   .. example::

      entry:NXentry
        data:NXdata
          x = [1, 2]

   .. example::
      :highlight: 3

      entry:NXentry
        data:NXdata
          x = [1, 2]  # described, data.field.items
            y = 1  # undescribed, check.field.described

.. rule:: data.attribute.items

   An attribute MUST NOT contain a group or a field, or have an attribute.

   .. example::

      entry:NXentry
        data:NXdata
          @signal = "counts"
          counts = [1, 2]

   .. example::
      :highlight: 3, 4

      entry:NXentry
        data:NXdata
          @signal = "counts"  # described, data.attribute.items
            @units = "s"  # undescribed, check.attribute.described
          counts = [1, 2]

   .. example::
      :highlight: 3, 4

      entry:NXentry
        data:NXdata
          @signal = "counts"  # described, data.attribute.items
            y = 1  # undescribed, check.field.described
          counts = [1, 2]

.. rule:: data.item.existence

   An item MUST NOT be a missing item.

   .. explanation::

      A missing item breaks this rule, also if the group or field should be in another
      file. The result is for the data file as it is now. So the result can change if
      somebody copies the data file without the other file.

      A missing item has no kind: see :ref:`check.item.kind`. So a group ignores a
      missing item only if it ignores both extra fields and extra groups. An
      :ref:`NXtransformations` ignores both, so it ignores a missing item. An
      :ref:`NXdata` ignores extra fields but not extra groups, so it does not.

   .. example::
      :highlight: 3

      entry:NXentry
        sample:NXsample
        my_sample -> /entry/sample

   .. example::

      entry:NXentry
        my_sample -> /entry/sample  # undescribed, data.item.existence
        data:NXdata
          x -> /entry/x  # undescribed, data.item.existence

The root group
##############

.. rule:: data.root.count

   A data file MUST have exactly one root group.

   .. example::

      /:NXroot
        entry:NXentry

   .. example::
      :highlight: 1, 3

      /:NXroot  # described, data.root.count
        entry:NXentry
      /:NXroot  # described, data.root.count

.. rule:: data.root.class
   :related-votes:
      2003, NXroot
      <https://www.nexusformat.org/NIACClasses.html#niac-decisions-on-nexus-classes>

   The root group MUST have the class :ref:`NXroot`.

   .. explanation::

      A file format can let a file omit this class: see :ref:`storage-hdf5.group.class`.

   .. example::
      :highlight: 1

      /:NXroot
        entry:NXentry

   .. example::

      /:NXentry  # data.root.class
        entry:NXentry

.. rule:: data.root.name

   The root group MAY have a name.
