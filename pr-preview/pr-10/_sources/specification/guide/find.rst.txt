.. _Specification-Using:

===========================================
Find out if a statement about NeXus is true
===========================================

1. Say which level the statement is about, and if it is about the meaning or about how
   it is written. Split it if it is about more than one.
2. Find the area, and search its page. The answer can need more than one statement:
   follow "Uses" and "Used by". If a word is not clear, follow the hyperlink to its
   meaning.
3. Read the status of what you find:

==================== ===================================================================
You find             Then
==================== ===================================================================
a decided statement  It is the answer.
a proposed statement It is not decided. The other chapters and the NXDL files apply. If
                     you cite it, say that it is proposed.
nothing              There is no statement for it. The other chapters and the NXDL
                     files apply. Do not conclude that it is allowed or forbidden. If
                     they are not clear, open an issue.
==================== ===================================================================

From the release in which it applies, a decided statement replaces the other texts of
NeXus about the same thing. If a text in the same release disagrees with it, that text
is a mistake: open an issue. For an older release, the texts of that release apply.

To cite a statement in this manual, refer to its ID: ``:ref:`content.group.class```
gives :ref:`content.group.class`. Elsewhere, use its address in
:ref:`Specification-List`, and give the release of NeXus.
