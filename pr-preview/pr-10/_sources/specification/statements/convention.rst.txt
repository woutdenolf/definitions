===========================================================
Area: ``convention`` (what NeXus classes say in their text)
===========================================================

Some rules of a NeXus class are only in the text of its documentation, because NXDL
has no XML element for them. An example is what the field ``definition`` can hold.
This area has these rules.

.. rule:: convention.definition.application
   :related-votes:
      2003, field definition
      <https://www.nexusformat.org/NIACClasses.html#niac-decisions-on-nexus-classes>
      2018, one string or an array of strings
      <https://www.nexusformat.org/NIAC2018Minutes.html#decision_string>

   The field ``definition`` of a group with the class :ref:`NXentry` or
   :ref:`NXsubentry` that is not the root group MUST have as value the NeXus name of an
   application definition in the applicable release, and not an array.

   .. explanation::

      The field says which application definition the group follows: see
      :ref:`check.position.application`. A value can be valid for one release and
      invalid for an older one, because the older release does not have this
      application definition.

      There is no rule yet that the group must contain what this application definition
      requires.

   .. example::
      :highlight: 2

      entry:NXentry
        definition = "NXmx"
        source:NXsource

   .. example::

      entry:NXentry
        definition = ["NXmx"]  # convention.definition.application
        source:NXsource  # undescribed, check.group.described

   .. example::

      entry:NXentry
        definition = "NXmxx"  # convention.definition.application
        source:NXsource  # undescribed, check.group.described

.. rule:: convention.default.last-group
   :related-votes:
      2014, default data to plot
      <https://www.nexusformat.org/NIAC2014_Meeting.html#thursday-afternoon>
      2018, groups that can have the attribute default
      <https://www.nexusformat.org/NIAC2018Minutes.html#decision_default>
      2018, one string or an array of strings
      <https://www.nexusformat.org/NIAC2018Minutes.html#decision_string>

   The attribute ``default`` of a group MUST lead to a group with the class
   :ref:`NXdata` or :ref:`NXentry`, in one or more steps. In each step, the value of
   ``default`` is not an array. The value is the name of a
   group that the group with this attribute directly contains. Then:

   - If this named group has one of these classes, the steps stop.
   - If not, the next step uses the attribute ``default`` of the named group.

   .. explanation::

      ``default`` leads to the data to plot, which is in a group ``NXdata``. The last
      group can also be an ``NXentry``. If this ``NXentry`` has the attribute
      ``default``, that attribute leads to the data. If not, the data to plot is in any
      ``NXdata`` in the ``NXentry``: see :ref:`Data Rules <Find-Plottable-Data-v3>`.

      The steps can go through ignored groups. If the first ``default`` is not ignored,
      the last group is judged too, also if it is in an ignored group: see
      :ref:`check.item.default-path`.

      There is no rule yet that the ``NXdata`` can be plotted, for example that it has
      the attribute ``signal``.

   .. example::
      :highlight: 2

      entry:NXentry
        @default = "stuff"
          scan:NXdata
        stuff:NXcollection
          @default = "raw"  # ignored
          raw  # ignored
            @default = "scan"  # ignored
            scan:NXdata  # ignored

   .. example::
      :highlight: 2

      /:NXroot
        @default = "entry"
        entry:NXentry
          data:NXdata

   .. example::

      entry:NXentry
        @default = "sample"  # convention.default.last-group
        sample:NXsample

   .. example::

      entry:NXentry
        @default = ["data"]  # convention.default.last-group
        data:NXdata
