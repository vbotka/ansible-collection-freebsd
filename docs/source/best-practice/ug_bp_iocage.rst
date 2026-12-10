.. _ug_bp_iocage:

.. index::
   single: iocage; Best practice - iocage
   single: thin jails; Best practice - iocage
   single: base jails; Best practice - iocage
   single: thick jails; Best practice - iocage

iocage
------

Binary Complexity vs. Module Coverage
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The `iocage(8)`_ CLI provides an extensive set of subcommands and options.
Attempting to support every feature natively within the
:ref:`vbotka.freebsd.iocage <ug_module_iocage>` Ansible module makes
maintenance and testing difficult.

Role Runner Tasks for Extended Features
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

For specialized workflows or edge cases not supported directly by the module,
use the ``runner`` tasks provided by `role vbotka.freebsd.iocage`_.

.. hint::

   Search the :ref:`genindex` for ``runner``.

Handling Non-Idempotent Commands
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

For non-idempotent operations (such as provisioning multiple instances with the
``--count`` option), execute the ``iocage`` command directly using
`ansible.builtin.command`_.

.. seealso::

   * `iocage Best Practices`_
   * `man iocage(8)`_
   * `iocage - FreeBSD Jail Manager`_
   * :ref:`ug_qa_iocage_storage_structure`
   * `iocage jail type - base jail vs clone. Which to choose?`_
