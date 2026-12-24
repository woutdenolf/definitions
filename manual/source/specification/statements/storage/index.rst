================================================================
Area: ``storage-<format>`` (how a file format holds the content)
================================================================

How a file format holds the content. Each file format with data files that use NeXus has
its own page:

.. toctree::
   :maxdepth: 1

   hdf5
   hdf4
   xml
   zarr

The chapter :ref:`Fileformat` also says how HDF5 and HDF4 hold the content. It calls
itself a guide. It says nothing about Zarr, and its text about XML is a comment in the
source, which the manual does not show. The proposal is that the statements for all four
file formats are a part of the NeXus standard, and replace the rules in that chapter. If
the chapter disagrees with a decided statement, see :ref:`Specification-Using`.

What is a group and a field?

.. quote-statements::
   storage-hdf5.item storage-hdf4.item
   storage-xml.item storage-zarr.item

What is an attribute?

.. quote-statements::
   storage-hdf5.attribute storage-hdf4.attribute
   storage-xml.attribute storage-zarr.attribute

Where is a group or a field?

.. quote-statements::
   storage-hdf5.item.location storage-hdf4.item.location
   storage-xml.item.location storage-zarr.item.location

What is the class of a group?

.. quote-statements::
   storage-hdf5.group.class storage-hdf4.group.class
   storage-xml.group.class storage-zarr.group.class

Some things are impossible in a format. Examples:

- In HDF5 and Zarr, an item that is not the root group always has a name. In HDF5, this
  name cannot be empty. In Zarr, only the name of an attribute can be empty.
- In XML, each group has a class.
- In HDF5 and Zarr, two groups or fields in one group cannot have the same name.
  In HDF4 and XML, they can.
