.. _Specification-Overview:

==========================================
Find out if a data file is NeXus compliant
==========================================

People often ask if a data file is "compliant" with NeXus. In the NeXus Specification,
the question is if it is a valid file. This is exactly what that means:

.. quote-statements:: check.validity.file check.validity.invalid

Check a file
############

1. Find the release of NeXus that applies to the file. If the attribute
   ``NeXus_release`` of the root group gives a release, use that one. If it gives a
   commit in the repository that ``NeXus_repository`` names, use that commit. If not,
   choose a release, for example the newest one: see :ref:`check.file.release`.
2. Find out how the file format stores groups, fields, attributes and locations: see the
   area :doc:`storage <../statements/storage/index>`.
3. Start with the root group, and do these steps for each item on each path:

   a. Find its coverage, which says if NeXus describes it: see
      :ref:`Specification-FindCoverage`.
   b. If the item is judged, find the rules that it breaks: see
      :ref:`Specification-FileRules`. Their key words give its validity: see
      :ref:`Specification-Validity`.
   c. If the item is a group, do these steps for each of its attributes, and for each
      group, field and missing item in it. If it is a field, do them for each of its
      attributes. If it is an attribute ``default`` that leads to an ``NXdata`` or an
      ``NXentry``, do them for this group on its default path: see
      :ref:`check.item.default-path`.

   The same item can have different results on different paths: see
   :ref:`Specification-Path`. A group can have a location in itself. So skip step c for
   a group that is already on the path with the same coverage and the same candidates
   for the items in it.

4. If no item is invalid on any path, the file is a valid file. Say for which release
   this is true.

:doc:`start` has an example of a file with its result. :ref:`Verification` lists
programs that check files. They can use other rules than the NeXus Specification. To
write such a program, you can use `nxspec.json <../../nxspec.json>`__: see
:doc:`../statements`.

.. _Specification-FindCoverage:

Find the coverage of an item
############################

The class of a group is used for two different things:

=================================== ====================================================
Question                            Where to look
=================================== ====================================================
Does NeXus describe the group?      In the class of its *parent*, which lists the groups
                                    that can be in the parent, each with a class
Does NeXus describe what is in it?  In the class of the group *itself*
=================================== ====================================================

The two answers are independent. Items in an undescribed group can be described, if the
group has a base class.

So a group without a class is undescribed, and what is in it is ignored:

.. example::

   entry:NXentry
     sample:NXsample
       name = "water"
       my_value = 5  # undescribed, check.field.described
     my_notes  # undescribed, data.group.class-presence
       temperature = 20  # ignored
     stuff:NXcollection
       temperature = 20  # ignored

The root group is always described. For each other item, ask these questions in this
order:

1. *Does anything say what can be in its parent?* If not, the item is ignored. This is
   so if the parent is ignored. It is also so if the parent is not the root group, and
   has no class or a class that is not a base class.

   The parent of ``temperature`` is ``my_notes``, which has no class. So ``temperature``
   is ignored.
2. *Does the class of its parent ignore it?* Some classes say that they ignore items.
   Then the item is ignored.

   The group ``stuff`` has the class :ref:`NXcollection`, which ignores all that is in
   it. So the ``temperature`` in ``stuff`` is ignored too.
3. *Does the class of its parent have a NeXus item that matches it?* If so, the item is
   described. If not, it is undescribed. An application definition can add NeXus items
   for this parent. A base class higher in the path can also add them, if it says what
   is in the parent: see :ref:`check.position.candidate`.

   The parent of ``my_notes`` is ``entry``, with the class :ref:`NXentry`. To match a
   NeXus group of ``NXentry``, a group must have the same class. ``my_notes`` has no
   class, so it is undescribed. ``sample`` has the class ``NXsample``, so it is
   described.

An undescribed item is judged, and an ignored item is not. So ``my_notes`` can break a
rule, and ``temperature`` cannot.

These steps leave out the rare cases: an item without a name, a missing item, an
attribute of a field, and the last group of a default path. The statements in
:ref:`Specification-Coverage` have all cases.

.. _Specification-FileRules:

The rules that an item can break
################################

This is the complete list for the release of this manual. For another release, use its
own manual. If that manual has no such rules, the rest of its text and the NXDL files of
that release say what is valid.

.. list-of-rules::

The NIAC has not approved a *draft*. So a result that depends on a draft says if the
file follows the proposal, not if it follows an approved standard.

What the result of the check says
#################################

- *An invalid file*: at least one item breaks a rule with MUST or MUST NOT. Correct
  these items.
- *A valid file with items that are not recommended*: these items break a rule with
  SHOULD or SHOULD NOT. Correct them, unless you have a good reason.
- *A valid file without such items*: it breaks none of these rules.

A valid file breaks no rule with MUST or MUST NOT. It can still be incomplete or wrong:
there are no rules yet about what the NXDL files require, such as an item that must be
in a group, a data type or units. For example, a file without an :ref:`NXentry` can be a
valid file, but :ref:`NXroot` requires one. To find what is required in a group, read
the NXDL file of its class. If the field ``definition`` gives an application definition,
also read that NXDL file.

That a file is valid does not make it a useful file:

- Many of its items can be ignored, or undescribed and only not recommended.
- NeXus does not say what an undescribed item means. The rules say if such an item is
  invalid or not recommended.
- NeXus does not say if the data itself is correct.
