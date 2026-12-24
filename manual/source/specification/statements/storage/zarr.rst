===================================================
Area: ``storage-zarr`` (how Zarr holds the content)
===================================================

.. term:: storage-zarr.file
   :words: Zarr hierarchy, Zarr hierarchies

   A Zarr hierarchy is a data file in the file format Zarr, version 2 or 3. Its root is
   a Zarr group.

   .. explanation::

      The `Zarr specifications
      <https://zarr-specs.readthedocs.io/en/latest/specs.html>`__ describe these
      formats. In Zarr, a "store" is the place that holds a hierarchy, such as a
      directory. In Zarr, the root can also be an array. Such a hierarchy has no groups,
      so it cannot hold the content of a data file.

.. mapping:: storage-zarr.item

   In a Zarr hierarchy:

   - The root group is the root of the hierarchy.
   - A group that is not the root group is a Zarr group.
   - A field is a Zarr array.

.. mapping:: storage-zarr.item.name

   In a Zarr hierarchy:

   - The root group has no name.
   - The name of a field, or of a group that is not the root group, is the name of its
     Zarr array or Zarr group.
   - The name of an attribute is the name of its user attribute.

.. mapping:: storage-zarr.attribute

   In a Zarr hierarchy, an attribute is a user attribute of a group or a field. These
   user attributes are not attributes:

   - ``NX_class`` of a group;
   - ``units`` of a field;
   - ``target`` of a group or a field.

   .. explanation::

      ``NX_class`` holds the class of the group, and ``units`` the units of the field. A
      class and units are properties: see :ref:`data.item.properties`.

      The NeXus Specification does not say yet what ``target`` means.

.. mapping:: storage-zarr.item.location

   In a Zarr hierarchy, each group and field that is not the root group has one
   location: the group that directly contains it, with its name. There are no missing
   items.

.. mapping:: storage-zarr.group.class
   :related-votes:
      2018, one string or an array of strings
      <https://www.nexusformat.org/NIAC2018Minutes.html#decision_string>

   In a Zarr hierarchy, the user attribute ``NX_class`` of a group gives its class. The
   class is the value of this user attribute.

   - If the value is not a string, is an empty string, or is stored as a list, the group
     still has a class. This class is not a base class.
   - The root group without this user attribute has the class :ref:`NXroot`.
   - Any other group without this user attribute has no class.

   .. example::
      :format: zarr
      :highlight: 2, 3

      entry:NXentry
        data
          @NX_class = "NXdata"

   .. example::
      :format: zarr
      :highlight: 2, 3

      entry:NXentry
        data  # undescribed, check.group.base-class
          @NX_class = ["NXdata"]

   .. example::
      :format: zarr
      :highlight: 2, 3

      entry:NXentry
        data  # undescribed, check.group.base-class
          @NX_class = {"name": "NXdata"}

.. mapping:: storage-zarr.field.units

   In a Zarr hierarchy, the user attribute ``units`` of a field holds its units.
