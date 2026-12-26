.. _Specification-LifeCycle:

============================================
Change a statement, and the vote of the NIAC
============================================

A statement belongs to a release of NeXus, as a NeXus class does. In one release, an ID
has one text. In a later release, the same ID can have another text. So a citation is
exact only with the release, for example "``content.group.class`` in v2026.01". If a
data file names an older release, the statements of that release apply: see
:ref:`check.file.release`. The PDF manuals of older releases are in the directory
`legacy_docs <https://github.com/nexusformat/definitions/tree/main/legacy_docs>`__.

An ID names the :word:`topic, topics` of a statement with an area, a subject and, in
most IDs, an aspect. The meaning of the statement can change while the topic stays the
same. What you can do depends on the status. If one of the statements is decided, use
the last column:

=========== ==================== =====================================================
You want to A proposed statement A decided statement
=========== ==================== =====================================================
change it   You can.             Keep the ID. The NIAC must approve it, unless it is a
                                 correction (see the text after this table).
rename it   You can.             Only if its topic changes. Then remove it, and add a
                                 statement with a new ID.
split it    You can.             The part with the same topic keeps the ID. The other
                                 parts get new IDs. The NIAC must approve it.
merge two   You can.             Keep the ID of the one that has the topic of the
                                 result, or use a new ID. Remove each old ID that you
                                 do not keep. The NIAC must approve it.
remove it   You can.             The NIAC must approve it. A replacement is not
                                 necessary. Add the ID to
                                 :ref:`Specification-Removed`. Do not use it for
                                 another topic.
restore it  You can.             If the topic is the same, use the old ID again, and
                                 take it off the list. The NIAC must approve it.
=========== ==================== =====================================================

A :word:`correction, corrections` of a decided statement keeps its meaning, for example
a typing error. It needs no vote if no example gets another result, and if no member of
the NIAC asks for a vote.

A new meaning also changes the meaning of the statements that use this one. Their text
and their ID can stay the same. Example: almost all statements use
:ref:`content.item.value`, directly or through other statements. If you remove a
statement, those that use it must change. To give a decided statement a new meaning, for
example a stricter rule, or to remove, split or merge it:

1. Change or remove the text in a pull request. Do not merge this before the vote.
2. Read the statements in the list "Used by", then those in their lists "Used by", and
   so on. Correct or remove each one that is no longer correct.
3. Correct the examples whose expected result changes. For a new meaning, add an example
   that shows the difference.
4. Ask for a vote: see :ref:`Specification-Vote`.

.. _Specification-Vote:

How the NIAC approves statements
################################

Only a vote of the NIAC makes a proposed statement a decided one, or gives a decided
statement a new meaning. The `constitution of the NIAC
<https://www.nexusformat.org/NIAC.html#constitution>`__ says how it decides. Also a new
rule can make data files invalid. So for each vote:

1. Compare the file ``nxspec.json`` of the last release, in ``legacy_docs``, with the
   one of your copy. The CI also does this, if there is such a file:

   .. code-block:: bash

      python3 -m dev_tools statements <old nxspec.json> <new nxspec.json>

   This lists the new, restored, changed and removed statements, the statements that use
   them, and the examples with another result. These examples show which data files
   become valid or invalid.
2. Put this list in the pull request. The vote is about the complete list, also about
   the statements that use a changed one and keep their text.
3. After the vote, put it in ``:decision:`` of each new, restored or changed statement
   that the NIAC approved. The statements that keep their text also keep their vote. Add
   each removed statement to :ref:`Specification-Removed`:

   .. code-block:: rst

      .. removed:: content.item.example
         :last-release: v2027.01
         :decision: 2028, <a few words> <https://...>
         :replaced-by: <IDs, if there are any>
4. Correct the other texts of the manual that disagree with a decided statement.
5. Make the list again before you merge. Another pull request can have changed a
   statement that yours uses. If the list is different, the NIAC must vote again.

A new text applies from the next release. If a data file does not name a release, it can
be checked for the new one, and a stricter rule can then make it invalid. Many files do
not name a release, so be careful with a stricter rule.
