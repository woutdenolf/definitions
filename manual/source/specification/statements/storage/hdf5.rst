===================================================
Area: ``storage-hdf5`` (how HDF5 holds the content)
===================================================

.. term:: storage-hdf5.file
   :words: HDF5 file, HDF5 files

   An HDF5 file is a data file in the file format HDF5.

   .. explanation::

      The `HDF5 documentation <https://support.hdfgroup.org/documentation/hdf5/latest/>`__
      describes this format.

.. mapping:: storage-hdf5.item
   :related-votes:
      2012, file formats
      <https://www.nexusformat.org/NIAC2012.html#meeting-minutes>

   In an HDF5 file:

   - The root group is the HDF5 root group of this HDF5 file.
   - Another group is another HDF5 group. It can be in another HDF5 file, also as the
     HDF5 root group of that file.
   - A field is an HDF5 dataset.

   These are not items:

   - an HDF5 named datatype;
   - an HDF5 link that leads to an HDF5 named datatype.

.. mapping:: storage-hdf5.item.name

   In an HDF5 file:

   - The name of a group or a field in a location is the name of the HDF5 link that
     gives this location. The root group has no name if it is the first item of a path.
   - The name of a missing item is the name of its HDF5 link.
   - The name of an attribute is the name of its HDF5 attribute.

.. mapping:: storage-hdf5.attribute

   In an HDF5 file, an attribute is an HDF5 attribute of a group or a field. These HDF5
   attributes are not attributes:

   - ``NX_class`` of a group;
   - ``units`` of a field;
   - ``target`` of a group or a field.

   .. explanation::

      ``NX_class`` holds the class of the group, and ``units`` the units of the field. A
      class and units are properties: see :ref:`content.item.properties`.

      The NeXus Specification does not say yet what ``target`` means.

.. mapping:: storage-hdf5.item.location
   :related-votes:
      2018, target of external links
      <https://www.nexusformat.org/NIAC2018Minutes.html#decision_target>
      2020, types of links
      <https://github.com/nexusformat/NIAC/issues/77#issuecomment-716643766>

   In an HDF5 file, each HDF5 link that leads to a group or a field gives a location of
   it: the group that contains the HDF5 link, with the name of the HDF5 link. This is
   the same for an HDF5 hard link, an HDF5 soft link and an HDF5 external link. An HDF5
   link that leads to no HDF5 object is a missing item.

   The HDF5 attribute ``target`` has no effect on this.

.. mapping:: storage-hdf5.group.class
   :related-votes:
      2016, strings of fixed and variable length
      <https://www.nexusformat.org/NIAC2016Minutes.html#variable-length-strings>
      2018, one string or an array of strings
      <https://www.nexusformat.org/NIAC2018Minutes.html#decision_string>

   In an HDF5 file, the class of a group is the value of its HDF5 attribute
   ``NX_class``, except in these cases:

   - An HDF5 root group without this HDF5 attribute has the class :ref:`NXroot`, also if
     it is the HDF5 root group of another HDF5 file.
   - Another group without this HDF5 attribute has no class.
   - A group has a class that is not a base class if the value is not a string, is an
     empty string, or is stored as an array.

   .. example::
      :format: hdf5
      :highlight: 2, 3

      entry:NXentry
        data
          @NX_class = "NXdata"

   .. example::
      :format: hdf5
      :highlight: 2, 3

      entry:NXentry
        data  # undescribed, check.group.base-class
          @NX_class = ["NXdata"]

   .. example::
      :format: hdf5
      :highlight: 2, 3

      entry:NXentry
        data  # undescribed, check.group.base-class
          @NX_class = 5

.. mapping:: storage-hdf5.field.units

   In an HDF5 file, the HDF5 attribute ``units`` of a field holds its units.
