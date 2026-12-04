.. _ug_best_practice:

Best Practice
*************

.. topic:: Binary Complexity vs. Module Coverage

   The ``iocage`` CLI contains an extensive set of subcommands and
   options. Attempting to support every feature natively within the
   ``iocage`` Ansible module makes maintenance and testing difficult.

.. topic:: Role Runner Tasks for Extended Features

   For specialized workflows or edge cases not supported directly by
   the module, use the ``runner`` tasks provided by the ``iocage``
   role.

.. topic:: Handling Non-Idempotent Commands

   For non-idempotent operations (such as provisioning multiple
   instances with ``--count``), execute the command directly using
   ``ansible.builtin.command``.

.. toctree::
   :maxdepth: 1

   best-practice/ug_bp_installation
   best-practice/ug_bp_workflow
   best-practice/ug_bp_iocage
   best-practice/ug_bp_connection
   best-practice/ug_bp_usecases
   best-practice/ug_bp_references
