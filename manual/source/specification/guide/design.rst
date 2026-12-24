.. _Specification-Design:

=================================
Why the statements have this form
=================================

This page gives the reasons for the form of the NeXus Specification, and what was
considered instead. Read it before you propose another form. The other standards and
programs on this page were compared in December 2026. They can be different now.

Why NeXus needs exact statements
################################

A program can check an NXDL file with ``nxdl.xsd``. But ``nxdl.xsd`` is only about NXDL
files. It does not say when a data file is correct, and no other text said this exactly:

============================== =====================================================
Question                       What gives the answer
============================== =====================================================
Is this NXDL file correct?     ``nxdl.xsd``
Is this data file correct?     Before the NeXus Specification: nothing exact. Now: the
                               statements, first of all in the area ``check``, for the
                               topics that they cover
============================== =====================================================

So each project made its own model of NeXus and its own validator, and these do not
always agree. The long-term goal of the NeXus Specification is that this is no longer
necessary: the same data file and the same release always give the same result, and a
program can use the statements directly.

Statements for people
#####################

These are the choices for the form of the statements:

- **The statements are separate from the older text of the manual, and replace its rules
  at the end.** The proposal is to remove the older rules when the statements cover all
  of NeXus. The other chapters then only explain NeXus, and can show or cite the
  statements.

  - *Similar to:* the `CF Conventions
    <https://cfconventions.org/cf-conventions/conformance.html>`__, which have a
    separate document with their requirements.
  - *Considered instead:* an ID at each paragraph of the older text, as in the Rust
    Reference. That text mixes rules, advice and examples, and parts of it disagree. So
    a page must first be written again before its paragraphs can have an ID.
  - *Considered instead:* remove the older rules of each topic when its statements are
    decided. One older text often has rules about several topics. So the chapters would
    be incomplete until the last topic.
  - *Cost:* until the end, a reader needs both. The older text and the statements can
    disagree: :ref:`Specification-Using` says what applies then.

- **The text of an ID has a meaning, and a number for each approved text, such as**
  ``data.group.class.1``. A reader sees what the statement is about. The number makes
  sure that an ID never gets another meaning.

  - *Similar to:* the `Rust Reference
    <https://rust-lang.github.io/reference/dev-guide/rules/index.html>`__, with IDs such
    as ``array.repeat.zero``. The identifiers of `GenBank
    <https://ncbi.nlm.nih.gov/genbank/sequenceids/>`__, a database of DNA, and of
    `ECLASS <https://eclass.eu/support/technical-specification/structure-and-elements/irdi>`__, a
    standard for product data, end with a version.
  - *Considered instead:* random IDs, as in the `Ferrocene Language Specification
    <https://github.com/rust-lang/fls>`__, or numbers only, as in many ontologies. They
    never have to change, but tell the reader nothing.
  - *Considered instead:* no number, and the release in each citation. If somebody omits
    the release, the text at the address can change its meaning.
  - *Considered instead:* a new number only for the changed statement. The statements
    that use it then get another meaning with the same ID.
  - *Cost:* a change of a basic term gives a new number to most statements. If the topic
    changes, the statement needs another ID: see :doc:`change`.

- **Each rule has one key word of BCP 14.**

  - *Similar to:* the specifications of `Zarr
    <https://zarr-specs.readthedocs.io/en/latest/v3/core/index.html>`__, `OME-Zarr
    <https://github.com/ome/ngff-spec>`__ and `openPMD
    <https://github.com/openPMD/openPMD-standard>`__.
  - *Considered instead:* normal English. The word "should" can then mean that something
    is required, or only that it is recommended.

- **What is correct and what something means are separate:** grammar and semantics, see
  :doc:`levels`.

  - *Similar to:* the design of computer languages. D. Harel and B. Rumpe, "Meaningful
    modeling: what's the semantics of 'semantics'?", *Computer* 37(10), 2004,
    https://doi.org/10.1109/MC.2004.172. It says that conditions on what is well-formed
    are a part of the syntax, not of the semantics.
  - *Considered instead:* "correct" as a part of the semantics. Then one word is used
    for two questions: is a file correct, and what does its data mean?

- **The statements on how a file format stores the content are separate.**

  - *Similar to:* `NWB <https://schema-language.readthedocs.io>`__, a standard for data
    of the brain. It describes the storage in HDF5 in a separate document.
  - *Considered instead:* statements that are written for HDF5. Each must then be
    written again for another file format.

- **The examples have an expected result, in a file that each program can read.**

  - *Similar to:* the tests of `JSON Schema
    <https://github.com/json-schema-org/JSON-Schema-Test-Suite>`__ and OME-Zarr, which
    do not depend on one program.
  - *Considered instead:* one program that decides what is correct. An error in that
    program is then a part of the standard.

- **A command shows what changed between two releases,** also which statements use a
  changed one: ``python3 -m dev_tools statements``.

  - *Similar to:* the Ferrocene Language Specification, which exports a checksum of each
    paragraph.
  - *Considered instead:* a comparison by a reviewer only. A reviewer can easily miss a
    statement that uses a changed one.

Two choices are about the tools of this manual:

- ``nxdl.xsd`` **cites the statements that it encodes.**

  - *Considered instead:* generate ``nxdl.xsd`` from another source. The NIAC must then
    choose a language for that source, and maintain the program that generates the file.
    For example, `LinkML <https://linkml.io>`__ generates files in many languages, but
    not in XSD.

- **The manual has its own Sphinx extension.**

  - *Considered instead:* `sphinx-needs <https://sphinx-needs.readthedocs.io>`__, which
    has IDs, a status and an export. The NIAC must then still maintain the code for the
    defined words and the examples, and also follow the changes of sphinx-needs.

Languages that a program can run
################################

The statements are written for people. A program can read their IDs, texts and examples
in `nxspec.json <../../nxspec.json>`__, but it cannot run them. Other standards use a
language that a program can run. NeXus does not use a new language now, but the
statements do not exclude any of these. A language could have three uses:

Check NXDL files
================

- *XSD* is what NeXus uses now, in ``nxdl.xsd``.
- `Schematron <https://schematron.com>`__ can express conditions that XSD cannot, for
  example between two parts of an NXDL file.

*Why not now:* there are only a few rules about NeXus classes, and ``nxdl.xsd`` already
encodes them. Schematron can be added when a rule needs it.

NeXus also used Schematron to check data files. From 2009, `a program
<https://github.com/nexusformat/definitions/issues/66>`__ made Schematron rules from the
NXDL files, for data files in XML. The `tool that ran these rules
<https://github.com/nexusformat/definitions/issues/251>`__ was removed in 2015, because
it was broken. These rules could not check a data file in HDF5 directly.

Describe data files, instead of NXDL
====================================

NXDL is one way to write NeXus classes. What a class means does not depend on it, so the
NIAC can choose another language later. Examples:

- `JSON Schema <https://json-schema.org>`__ is for JSON. Its specification says exactly
  when data agrees with a schema, and many programs check this. Some programs use it for
  HDF5, such as `hdf5schema <https://pypi.org/project/hdf5schema/>`__.
- `SHACL <https://www.w3.org/TR/shacl/>`__ is for graphs in RDF. Its specification also
  says exactly when data agrees with it. A data file must first be converted. Some
  programs do this for HDF5, such as `h5rdmtoolbox
  <https://h5rdmtoolbox.readthedocs.io>`__.
- `NWB <https://schema-language.readthedocs.io>`__ has the language that is most similar
  to NXDL. It describes a tree of data as NXDL does, and it has inheritance.

*Why not now:* a general validator could then check data files. But to convert the NeXus
definitions, you must first know exactly what they mean for a data file, and this is
what the statements say. With another language, only the statements about NXDL change.

Add an expression to a rule
===========================

- `FHIRPath <https://hl7.org/fhirpath/N1/>`__ is used in FHIR, a standard for medical
  data. FHIR gives each condition a key, a text and an expression in this language.
- `BIDS
  <https://bids-specification.readthedocs.io/en/stable/appendices/schema.html>`__, a
  standard for data of the brain, gives each check a code, a message, a severity and
  expressions. It also generates parts of its text from the same source, so that the two
  agree.

*Why not now:* the NIAC must first choose a language that can also express the coverage,
which depends on all NeXus items that can describe an item. Each rule already has an ID,
a text and examples, so an expression can be added later.
