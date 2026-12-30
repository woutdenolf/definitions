===================================================
Area: ``storage-hdf4`` (how HDF4 holds the content)
===================================================

There are data files in HDF4 that use NeXus. These statements say what is in them. Most
of these files were written with the :ref:`NeXus API <NAPI>`, which is no longer
maintained.

The chapter :ref:`Fileformat` says that HDF4 does not support attributes of a group.
HDF4 supports them, and there are data files that have them.

.. term:: storage-hdf4.file
   :words: HDF4 file, HDF4 files

   An HDF4 file is a data file in the file format HDF4.

   .. explanation::

      The `HDF documentation <https://support.hdfgroup.org/documentation/>`__ describes
      this format.

.. mapping:: storage-hdf4.item
   :related-votes:
      2007, HDF4
      <https://www.nexusformat.org/NIAC2007_Minutes.html#hdf4>

   In an HDF4 file:

   - The root group contains each vgroup and each SDS for which one of these is true:

     - it is in no vgroup;
     - all vgroups that it is in are not items.
   - A group that is not the root group is a vgroup.
   - A field is a scientific data set (SDS).

   These objects are not items:

   - a vgroup with the HDF4-class ``CDF0.0``, ``Var0.0``, ``Dim0.0``, ``UDim0.0``,
     ``RIG0.0`` or ``RI0.0``;
   - a coordinate variable of the HDF4 library.

   A vgroup with the HDF4-class ``NAPIlink`` and an SDS with the HDF4 attribute
   ``NAPIlink`` are not a group or a field: see :ref:`storage-hdf4.item.location`.

   .. explanation::

      The HDF4 library makes these vgroups for itself. It also makes coordinate
      variables for the dimensions of an SDS.

.. mapping:: storage-hdf4.item.name

   In an HDF4 file:

   - The root group has no name.
   - A field, or a group that is not the root group, has the name of its SDS or vgroup.
   - An object with ``NAPIlink`` can give another location of a group or a field. In
     that location, the group or field has the name of this object.
   - A missing item has the name of the object with ``NAPIlink`` that is this missing
     item.
   - A vgroup without a name has an empty name.
   - The name of an attribute is the name of its HDF4 attribute.

.. mapping:: storage-hdf4.attribute

   In an HDF4 file:

   - An attribute of the root group is a global attribute of the file.
   - An attribute of a group that is not the root group is an HDF4 attribute of its
     vgroup.
   - An attribute of a field is an HDF4 attribute of its SDS.

   These HDF4 attributes are not attributes:

   - the global attribute ``NX_class``;
   - ``units`` of a field;
   - ``target`` and ``NAPIlink`` of a group or a field.

   .. explanation::

      ``NX_class`` holds the class of the root group, and ``units`` the units of the
      field. A class and units are properties: see :ref:`data.item.properties`.

      ``NAPIlink`` gives a location: see :ref:`storage-hdf4.item.location`. The NeXus
      Specification does not say yet what ``target`` means.

.. mapping:: storage-hdf4.item.location

   In an HDF4 file, a location of a group or a field is a group that directly contains
   its vgroup or SDS, with the name of this vgroup or SDS.

   These objects give another location of a group or a field:

   - a vgroup with the HDF4-class ``NAPIlink``;
   - an SDS with the HDF4 attribute ``NAPIlink``.

   This location is the group that directly contains the object, with the name of the
   object.

   The HDF4 attribute ``NAPIlink`` of the object holds two numbers: a tag (first) and a
   reference number (second). They say for which group or field the object gives a
   location. They can be the numbers of another object with ``NAPIlink``. Then both
   objects give a location of the same group or field. An object that does not lead to a
   group or a field in this way is a missing item.

.. mapping:: storage-hdf4.group.class

   In an HDF4 file:

   - The class of the root group is the value of the global attribute ``NX_class``,
     without null characters at the end. Without this global attribute, it is
     :ref:`NXroot`. If the value is not a text, or is an empty text, the root group has
     a class that is not a base class.
   - The class of a group that is not the root group is the HDF4-class of its vgroup. A
     vgroup with an empty HDF4-class is a group without a class.

   .. explanation::

      HDF4 can store a vgroup without a class in only one way: with an empty HDF4-class.
      So an empty HDF4-class means no class.

      HDF5 is different, because a group can omit ``NX_class``. So in HDF5, an empty
      ``NX_class`` is a class, and it is not a base class. The global attribute
      ``NX_class`` in HDF4 can also be omitted. So if it is empty, the class is not a
      base class.

.. mapping:: storage-hdf4.field.units

   In an HDF4 file, the HDF4 attribute ``units`` of a field holds its units.
