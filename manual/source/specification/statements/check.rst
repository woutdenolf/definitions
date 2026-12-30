===========================================
Area: ``check`` (if a data file is correct)
===========================================

How to decide if a data file is correct. :doc:`../guide/check` has the steps. The check
judges a *path*, such as ``/entry/instrument/detector``, and not only the ``detector``.
It finds the *coverage* of the item on this path, which says if NeXus describes it. If
the item is judged, the check also finds its *validity*, which says if it is correct.

A :word:`validator, validators` is a program that does this check. These statements
define the coverage and the validity. They do not say how a validator shows them to its
user: for example, if it gives a warning for an undescribed field, or lists what it
ignored.

.. _Specification-Path:

Paths
#####

.. term:: check.item.kind
   :words: kind

   The kind of an item or a NeXus item is group, field or attribute.

   A missing item has no kind.

   A NeXus link has the kind of its NeXus target:

   - What is said about a NeXus group is also said about a NeXus link of kind group.
   - What is said about a NeXus item for fields is also said about a NeXus link of kind
     field.

   A NeXus link has its own NeXus name and allows its own names. What belongs to it is
   what belongs to its NeXus target. A NeXus link of kind group has the type of its
   NeXus target. A NeXus link without a NeXus target has no kind.

   .. explanation::

      Example: a NeXus link with a NeXus group as its NeXus target has the kind group.
      So it can match a group.

.. term:: check.item.path
   :words: path, paths

   A path is a series of items that starts with the root group. What comes next after
   each item is one of these:

   - after a group: an item that the group directly contains, or an attribute of the
     group;
   - after a field: an attribute of the field;
   - after an attribute ``default`` that obeys :ref:`convention.default.last-group`: all
     the groups that the steps of that rule give, in the order of the steps.

   A path that goes into these groups cannot end before the last of them. After the last
   of them, it can continue as after any group.

   A group or field after the root group can have more than one location. Each time a
   path goes through this group or field, it uses one of these locations, and the group
   or field has the name that it has there.

   Only the first item of a path counts as the root group, also if the root group has a
   location.

   A path leads to its last item. What is true for an item on one path has no effect on
   another path to the same item.

   .. explanation::

      More than one path leads to an item with more than one location. So it can be
      valid on one path, invalid on another path, and ignored on a third path.

      In the example, two paths lead to the field ``my_value``. On the path
      ``/entry/stuff/raw/my_value`` it is ignored. On the path
      ``/entry/sample/my_value`` it is judged. The lines below ``sample`` show this
      path: they are not other items in the file.

      A group can have a location in itself. Then there is no limit on the number of
      paths. The number of different results does have a limit.

   .. example::
      :highlight: 3, 6

      entry:NXentry
        sample -> /entry/stuff/raw
          my_value = 5  # undescribed, check.field.described
        stuff:NXcollection
          raw:NXsample  # ignored
            my_value = 5  # ignored

.. term:: check.item.default-path
   :words: default path, default paths

   A default path follows the values of the attribute ``default`` from group to group.
   It starts at an attribute ``default`` that obeys the rule
   :ref:`convention.default.last-group`, and it consists of:

   - the path to this attribute, such as ``/entry/@default``;
   - the group that the attribute names;
   - if this group is not an :ref:`NXdata` or an :ref:`NXentry`, the group that its own
     ``default`` names, and so on, up to the first :ref:`NXdata` or :ref:`NXentry`.

   .. explanation::

      In the example, ``entry`` has ``default = "stuff"`` and ``stuff`` has
      ``default = "my-scan"``. So the default path of ``entry`` is
      ``/entry/@default/stuff/my-scan``.

      The group ``my-scan`` is thus on two paths, and each path is judged on its own:

      - on ``/entry/stuff/my-scan`` it is ignored, because ``stuff`` is an
        :ref:`NXcollection`;
      - on the default path it is judged: the ``-`` in the name ``my-scan`` breaks
        :ref:`data.item.name-pattern`.

      The lines below ``@default`` show the last group of the default path and what is
      in it (lines 3 and 4). They are not other items in the file.

   .. example::
      :highlight: 3, 4, 7, 8

      entry:NXentry
        @default = "stuff"
          my-scan:NXdata  # described, data.item.name-pattern
            sample:NXsample  # undescribed, check.group.described
        stuff:NXcollection
          @default = "my-scan"  # ignored
          my-scan:NXdata  # ignored
            sample:NXsample  # ignored

.. term:: check.item.parent
   :words: parent

   The parent of an item on a path is the last item before it on this path that is not
   an attribute.

   .. explanation::

      Only on a default path
      does an attribute come before another item. In the path ``/entry/@default/data``,
      the parent of ``data`` is ``entry``.

.. _Specification-Position:

Which NeXus items can describe an item
######################################

.. term:: check.file.release
   :related-votes:
      2024, attributes of the root group
      <https://github.com/nexusformat/definitions/pull/1418#issuecomment-2383551569>
      2018, one string or an array of strings
      <https://www.nexusformat.org/NIAC2018Minutes.html#decision_string>
   :words: applicable release

   The applicable release is the release of NeXus, or the commit in a repository with
   NeXus definitions, that applies to a data file:

   - if the value of the attribute ``NeXus_release`` of the root group is not an array,
     and names a release: this release;
   - if ``NeXus_release`` names a commit, the attribute ``NeXus_repository`` of the root
     group names the repository of this commit, and the values of these two attributes
     are not arrays: this commit;
   - in all other cases: any release that the person who checks the data file chooses.

   A release is named by its tag, with or without the ``v`` at the start. A commit is
   named as the documentation of ``NeXus_release`` in :ref:`NXroot` says. If the release
   or the commit does not exist, the last case applies.

   This means:

   - Only the NeXus definitions in the applicable release count.
   - Only the rules in the applicable release apply, and their words have the meaning of
     that release. If the applicable release has no rules, its manual and its NeXus
     definitions say what is correct.
   - The result is only for this release, or for this commit in this repository.

   .. explanation::

      The NeXus definitions can differ between releases. Example: a class can be a base
      class in one release only. So a data file is never just "valid", but for example
      "valid for release v2024.02".

      A writer that names a release in the data file thus knows which NeXus classes and
      rules apply. You can also ask another question, for example: if this file named a
      newer release, would it be valid?

      So if a later release adds or changes a rule, a term or a mapping, the result for
      a data file that names an older release does not change.

      The repository can be a copy of the NeXus definitions with changes, for example of
      a facility. The classes and the rules in this copy then apply. "Valid" for a
      commit in such a copy does not mean "valid" for a release of NeXus.

      If ``NeXus_release`` has another value, such as a typing error, any release
      applies. This is also true for a commit without ``NeXus_repository``.

.. term:: check.position.entry
   :related-votes:
      2010, NXsubentry
      <https://www.nexusformat.org/NIACDesign.html#base-classes-and-application-definition-general-rules>
   :words: entry group

   The entry group of an item on a path is the last group before it on this path for
   which both of these are true:

   - the group is not the root group;
   - the class of the group is :ref:`NXentry` or :ref:`NXsubentry`.

.. term:: check.position.application
   :words: application definition of the entry

   The application definition of the entry is the application definition for which both
   of these are true:

   - it is in the applicable release;
   - the value of the field ``definition`` of the entry group is not an array, and is
     equal to the NeXus name of this application definition.

   There is no application definition of the entry in these cases:

   - there is no entry group;
   - the field ``definition`` is missing;
   - there is no application definition for which both conditions above are true.

.. term:: check.group.comparison-class
   :words: comparison class

   The comparison class of a group is:

   - for the root group: :ref:`NXroot`, also if the root group has another class;
   - for a group that is not the root group: the NeXus class in the applicable release
     with a NeXus name that is equal to the class of the group. If there is no such
     NeXus class, the group has no comparison class.

.. term:: check.item.match
   :words: match, matches

   A NeXus item matches an item if all of these are true:

   - they have the same kind;
   - the NeXus item allows the name of the item;
   - if the item is a group, the type of the NeXus item is equal to the class of the
     group.

   A NeXus item does not match these items:

   - an item without a name;
   - a missing item;
   - a group without a class.

   It makes no difference how many locations the item has. So a NeXus link can also
   match a field with only one location.

   The rules :ref:`data.item.name-pattern` and :ref:`data.item.name-length` have
   no effect on this.

   .. explanation::

      A group thus never gets a class from its name. In the example, the group ``notes``
      has the class ``NXdata``. The NeXus group ``notes`` of ``NXentry`` has the type
      ``NXnote``, so it does not match this group, although the name is the same. The
      NeXus group of type ``NXdata``, which allows all names, does match it.

   .. example::
      :highlight: 2

      entry:NXentry
        notes:NXdata

.. term:: check.position.corresponds
   :related-votes:
      2024, name of the entry group
      <https://github.com/nexusformat/definitions/issues/1438#issuecomment-2380634851>
   :words: corresponds to, correspond to

   Here, G is a group on a path and N is a NeXus group. G corresponds to N in these
   cases:

   - Both of these are true:

     - N matches G;
     - N belongs to the comparison class of the parent of G, or to a NeXus group that
       the parent of G corresponds to.

   - All of these are true:

     - G has the class :ref:`NXentry` or :ref:`NXsubentry`, and is not the root group;
     - N has the type ``NXentry``, with any NeXus name;
     - N belongs to the application definition of the entry for the items directly in G.

   .. explanation::

      A NeXus definition can say more about a group than the NeXus class of that group
      does. The candidates for the items in the group then come from both: see
      :ref:`check.position.candidate`.

      In the example, :ref:`NXsample` has no NeXus item for ``substrate_material``. The
      group ``substrate`` in ``lens`` corresponds to the NeXus group ``substrate`` of
      the base class :ref:`NXoptical_lens`. This NeXus group has a NeXus item for
      ``substrate_material``. The application definition adds only the group ``lens``.

   .. example::
      :highlight: 5, 6, 8

      entry:NXentry
        definition = "NXoptical_spectroscopy"
        instrument:NXinstrument
          lens:NXoptical_lens
            substrate:NXsample
              substrate_material = "SiO2"
        sample:NXsample
          substrate_material = "SiO2"  # undescribed, check.field.described

.. term:: check.position.candidate
   :words: candidate, candidates

   If the parent of an item is a group, the candidates for the item are:

   - the NeXus items that belong to the comparison class of the parent;
   - the NeXus items that belong to one of the NeXus groups that the parent corresponds
     to.

   If the parent is a field, first take the candidates for the field that match it. The
   candidates for the item are the NeXus items for attributes that belong to one of
   these.

   .. explanation::

      An application definition thus adds candidates, and never removes one. In the
      example, :ref:`NXentry` does not contain a NeXus group of type ``NXsource``, but
      the application definition :ref:`NXmx` adds one.

   .. example::
      :highlight: 3, 5

      entry:NXentry
        definition = "NXmx"
        source:NXsource
      other_entry:NXentry
        source:NXsource  # undescribed, check.group.described

   .. explanation::

      A group of class :ref:`NXsubentry` has its own application definition, which adds
      candidates in this group. The application definition of the surrounding
      :ref:`NXentry` also adds candidates there, but only if it has a NeXus group that
      matches the :ref:`NXsubentry`.

      In the example, :ref:`NXmx` has no such NeXus group. Its NeXus group of type
      ``NXsource`` is directly in its entry, so it adds nothing in ``processed``.
      :ref:`NXarpes` has a NeXus group of type ``NXsource`` only in its instrument.

   .. example::
      :highlight: 6, 9

      entry:NXentry
        definition = "NXmx"
        source:NXsource
        processed:NXsubentry
          definition = "NXarpes"
          source:NXsource  # undescribed, check.group.described
        other_processed:NXsubentry
          definition = "NXmx"
          source:NXsource

   .. explanation::

      The candidates depend on the path. A group can have a second location in an entry.
      The application definition of that entry adds candidates for this location too.

      In the example, ``sample`` is in ``raw`` and has a second location in ``entry``.
      Only the application definition :ref:`NXtomo` describes ``y_translation``. So the
      field is described on the path through ``entry``, but not on the path through
      ``raw``.

   .. example::
      :highlight: 4, 7

      entry:NXentry
        definition = "NXtomo"
        sample -> /raw/sample
          y_translation = [0, 1]
      raw:NXentry
        sample:NXsample
          y_translation = [0, 1]  # undescribed, check.field.described

   .. explanation::

      The same is true for a default path. In the next example, only :ref:`NXazint1d`
      describes ``interpretation``. So the attribute is described on both paths, also on
      the default path (line 5).

   .. example::
      :highlight: 5, 7

      entry:NXentry
        definition = "NXazint1d"
        @default = "data"
          data:NXdata
            @interpretation = "spectrum"
        data:NXdata
          @interpretation = "spectrum"

.. term:: check.position.declared
   :words: declared, extra

   An item on a path is declared if a candidate matches it. If not, it is extra.

.. _Specification-Coverage:

Coverage
########

:ref:`Specification-FindCoverage` has the steps, with an example.

.. term:: check.coverage
   :words: coverage

   The coverage of an item on a path is ignored, described or undescribed.

.. term:: check.coverage.ignored
   :words: ignored

   There are two cases.

   The last group of a default path is ignored only if the last attribute ``default`` on
   this path is ignored.

   Any other item is ignored only if one of these is true:

   - Its parent is ignored.
   - Nothing says what can be in its parent. This is so only if the parent is one of
     these:

     - a group that is not the root group, and that has no class, a class that is not a
       base class, or no name;
     - a field without a name.

   - It is ignored by a class, such as :ref:`NXcollection`.

   .. explanation::

      The class of a group says what can be in the group. So a wrong or missing class
      has an effect on the items in the group: these are ignored. The class of a group
      does not decide if this group itself is ignored: the parent of the group decides
      this. In the example, ``my_notes`` has no class, but it is not ignored, because it
      is in ``entry``, which has the class ``NXentry``. See
      :ref:`Specification-FindCoverage`.

   .. example::
      :highlight: 3, 5, 6

      entry:NXentry
        my_notes  # undescribed, data.group.class-presence
          temperature = 20  # ignored
        monitor:NXmonitr  # undescribed, check.group.base-class
          data:NXdata  # ignored
            x = [1, 2]  # ignored

.. term:: check.coverage.ignored-by-class
   :words: ignored by a class

   Here, the class is the comparison class of the parent of the item. An item whose
   parent is a group is ignored by a class if one of these is true:

   - it is declared, and the class ignores declared items;
   - it is an extra group, and the class ignores extra groups;
   - it is an extra field, and the class ignores extra fields;
   - it is an extra attribute, and the class ignores extra attributes;
   - it is a missing item, and the class ignores extra groups and extra fields.

   An item whose parent is a field is not ignored by a class.

   .. explanation::

      In the example, :ref:`NXcollection` ignores all items. :ref:`NXdata` ignores extra
      fields and attributes, but not extra groups. :ref:`NXtransformations` ignores
      extra groups, fields and attributes. The attribute of the field ``data`` is not
      directly in ``NXdata``, so ``NXdata`` does not ignore it.

   .. example::
      :highlight: 3, 5, 8

      entry:NXentry
        stuff:NXcollection
          temperature = 20  # ignored
        data:NXdata
          @my_note = "test"  # ignored
          data = [1, 2]
            @my_note = "test"  # undescribed, check.attribute.described
          sample:NXsample  # undescribed, check.group.described
        sample:NXsample
          axes:NXtransformations
            beam:NXbeam  # ignored
              distance = 2.5  # ignored

.. term:: check.coverage.described
   :words: described

   An item is described if both of these are true:

   - it is not ignored;
   - it is declared, or it is the last group of a default path.

   The root group is always described.

.. term:: check.coverage.undescribed
   :words: undescribed

   An item is undescribed if both of these are true:

   - it is not ignored;
   - it is not described.

.. _Specification-Validity:

Validity
########

.. term:: check.validity
   :words: validity

   The validity of a judged item is invalid, valid but not recommended, or valid. An
   item that is not judged has no validity.

   .. explanation::

      The validity is about the last item of the path only. An invalid group does not
      make its parent invalid.

.. term:: check.validity.judged
   :words: judged

   An item is judged if it is not ignored.

.. term:: check.validity.key-word
   :words: key word, key words

   A key word is one of these, in capitals:

   - ``MUST``;
   - ``MUST NOT``;
   - ``SHOULD``;
   - ``SHOULD NOT``;
   - ``MAY``.

   It has the meaning that the standard BCP 14 gives it.

   .. explanation::

      See `BCP 14 <https://www.rfc-editor.org/info/bcp14>`__.
      :ref:`Specification-Reading` has a short form of these meanings.

.. term:: check.validity.rule
   :words: rule, rules

   A rule says what is correct in a data file or in NeXus. It has exactly one key word.

.. term:: check.validity.breaks
   :words: breaks, break

   A judged item breaks a rule if both of these are true:

   - the rule is about this item;
   - the item does not obey the rule.

   To know which items a rule is about, read the words before its key word. The rule is
   about each item that these words describe.

.. term:: check.validity.invalid
   :words: invalid

   A judged item is invalid if it breaks a rule with one of these key words:

   - ``MUST``;
   - ``MUST NOT``.

.. term:: check.validity.not-recommended
   :words: valid but not recommended

   A judged item is valid but not recommended if both of these are true:

   - it is not invalid;
   - it breaks a rule with one of these key words:

     - ``SHOULD``;
     - ``SHOULD NOT``.

.. term:: check.validity.valid
   :words: valid

   A judged item is valid if it breaks no rule.

.. term:: check.validity.file
   :words: valid file, invalid file

   A data file is an invalid file if at least one of its items is invalid on at least
   one path. Otherwise, it is a valid file.

Rules
#####

.. rule:: check.group.base-class

   A group that has a class and is not the root group MUST have a base class as its
   class.

   .. explanation::

      These groups are thus invalid:

      - a group with the class of an application definition, such as :ref:`NXmx`;
      - a group with a class that is not in the applicable release, such as a typing
        error or a class of your own.

      Nothing says what can be in these groups. So all items in them are ignored. Only
      items on a default path can be an exception: see :ref:`check.coverage.ignored`.

   .. example::
      :highlight: 2

      entry:NXentry
        sample:NXsample

   .. example::

      entry:NXentry
        sample:NXsampel  # undescribed, check.group.base-class

.. rule:: check.group.described

   A group MUST be described if all of these are true:

   - it is not the root group;
   - it has a name;
   - its class is a base class.

   .. explanation::

      A group that is not ignored is described if a candidate matches it: a NeXus group
      that allows the name of the group and has its class as type. See
      :ref:`check.position.candidate`.

      One exception: the last group of a default path is always described.

      A group with more than one location must be described in each of them.

      The documentation of :ref:`NXroot` says that NeXus tools do not validate extra
      groups in the root group. This rule makes such a group invalid if its class is a
      base class.

   .. example::
      :highlight: 3

      entry:NXentry
        data:NXdata
        sample:NXsample

   .. example::

      entry:NXentry
        data:NXdata
          sample:NXsample  # undescribed, check.group.described

   .. explanation::

      In the next example, one group has two locations. NeXus describes an ``NXsample``
      in an ``NXentry``, but not in an ``NXdata``.

   .. example::

      entry:NXentry
        sample:NXsample
        data:NXdata
          my_sample -> /entry/sample  # undescribed, check.group.described

.. rule:: check.field.described

   A field SHOULD be described.

   .. explanation::

      A field that is not ignored is described if a candidate matches it: a NeXus item
      for fields that allows the name of the field. See :ref:`check.position.candidate`.

      A field with more than one location should be described in each of them.

   .. example::
      :highlight: 3

      entry:NXentry
        sample:NXsample
          temperature = 300

   .. example::

      entry:NXentry
        sample:NXsample
          my_value = 5  # undescribed, check.field.described

.. rule:: check.attribute.described

   An attribute SHOULD be described.

   .. explanation::

      An attribute that is not ignored is described if a candidate matches it: a NeXus
      item for attributes that allows the name of the attribute. See
      :ref:`check.position.candidate`.

   .. example::
      :highlight: 2

      entry:NXentry
        @default = "data"
        data:NXdata

   .. example::

      entry:NXentry
        @my_note = "test"  # undescribed, check.attribute.described
