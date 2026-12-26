=================================================
Area: ``storage-xml`` (how XML holds the content)
=================================================

There are data files in XML that use NeXus. These statements say what is in them. Most
of these files were written with the :ref:`NeXus API <NAPI>`, which is no longer
maintained.

.. term:: storage-xml.file
   :words: XML file, XML files

   An XML file is a data file in the file format XML.

   .. explanation::

      The `XML standard <https://www.w3.org/TR/xml/>`__ describes this format. An NXDL file
      also uses XML, but it is not a data file.

.. mapping:: storage-xml.item
   :related-votes:
      2012, file formats
      <https://www.nexusformat.org/NIAC2012.html#meeting-minutes>

   In an XML file:

   - The root group is the root element.
   - Another group is an element that a group directly contains and that has the XML
     attribute ``name``.
   - A field is an element that a group directly contains and that does not have the XML
     attribute ``name``.

   The element ``NAPIlink`` is not a group or a field: see
   :ref:`storage-xml.item.location`.

.. mapping:: storage-xml.item.name

   In an XML file:

   - The name of a group is the value of its XML attribute ``name``. Without this XML
     attribute, the root group has no name.
   - The name of a field is the XML name of its element.
   - In a location that a ``NAPIlink`` gives, the name of a group or a field is that of
     the ``NAPIlink``.
   - The name of a ``NAPIlink`` is the value of its XML attribute ``name``. Without this
     XML attribute, it is the last name in its XML attribute ``target``.
   - The name of an attribute is the name of its XML attribute.

.. mapping:: storage-xml.attribute

   In an XML file, an attribute is an XML attribute of a group or a field. These XML
   attributes are not attributes:

   - ``name`` and ``NX_class`` of a group;
   - ``NAPItype`` and ``units`` of a field;
   - ``target`` of a group or a field;
   - an XML attribute that declares or uses an XML namespace.

   .. explanation::

      ``name``, ``NAPItype`` and ``units`` hold properties: see
      :ref:`content.item.properties`. ``NX_class`` has no effect. The NeXus
      Specification does not say yet what ``target`` of a group or a field means.

.. mapping:: storage-xml.item.location

   In an XML file, a location of a group or a field is the group that directly contains
   its element, with its name. An element ``NAPIlink`` in a group gives another location
   of a group or a field: the group that contains the ``NAPIlink``, with the name of the
   ``NAPIlink``.

   The XML attribute ``target`` of the ``NAPIlink`` says which group or field this is.
   It has a ``/`` and a name for each element from the root element to the last one. The
   root element itself is not in it. Each of these elements directly contains the next
   one. If more than one series of elements fits, it is the one that is first in the XML
   file.

   The last element is that of the group or field, or is another ``NAPIlink``. In the
   second case, both give a location of the same group or field. The elements before the
   last one are not a ``NAPIlink``. A ``NAPIlink`` that does not lead to a group or a
   field in this way is a missing item.

   .. explanation::

      Example: ``/entry/title`` is the field ``title`` in the group ``entry``, which is
      in the root group.

.. mapping:: storage-xml.group.class

   In an XML file, the class of a group is the XML name of its element.

.. mapping:: storage-xml.field.type

   In an XML file, the XML attribute ``NAPItype`` of a field holds two properties:

   - It starts with the data type of the field.
   - If the value is an array, its shape follows in square brackets, with a comma
     between the numbers.

   A field without ``NAPItype`` has a text as its value.

   .. explanation::

      Example: ``NX_FLOAT32[2,3]`` is an array with the shape 2 by 3.

.. mapping:: storage-xml.field.units

   In an XML file, the XML attribute ``units`` of a field holds its units.

Example
#######

.. code-block:: xml

   <NXroot>
     <NXentry name="entry" default="data">
       <title>A title</title>
       <NXdata name="data">
         <x NAPItype="NX_INT32[3]" units="mm">1 2 3</x>
         <NAPIlink target="/entry/title"/>
       </NXdata>
     </NXentry>
   </NXroot>
