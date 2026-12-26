======================================================
Area: ``convention`` (what NeXus classes say or share)
======================================================

What one NeXus class says, and the conventions that NeXus classes share.

.. rule:: convention.definition.application
   :related-votes:
      2003, field definition
      <https://www.nexusformat.org/NIACClasses.html#niac-decisions-on-nexus-classes>
      2018, one string or an array of strings
      <https://www.nexusformat.org/NIAC2018Minutes.html#decision_string>

   The field ``definition`` of a group with the class :ref:`NXentry` or
   :ref:`NXsubentry` that is not the root group MUST have a value for which both of
   these are true:

   - it is not an array;
   - it is the NeXus name of an application definition in the applicable release.

   .. explanation::

      The field says which application definition the group follows: see
      :ref:`check.position.application`. It can be valid for one release and invalid for
      an older one, which does not have this application definition.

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
   ``default`` is not an array. It is the name that a group has in the group with this
   attribute. Then:

   - If the group with this name has one of these classes, the steps stop.
   - If not, the next step uses the attribute ``default`` of that group.

   .. explanation::

      ``default`` leads to the data to plot, which is in a group ``NXdata``. The last
      group can also be an ``NXentry``. If it has the attribute ``default``, this leads
      to the data. If not, the data to plot is in any ``NXdata`` in it: see
      :ref:`Data Rules <Find-Plottable-Data-v3>`.

      The steps can go through ignored groups. If this
      ``default`` is not ignored, the last group is judged too, also in an ignored
      group: see :ref:`check.item.default-path`.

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
