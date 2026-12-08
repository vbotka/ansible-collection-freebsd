.. _ug_bp_workflow:

.. index::
   single: workflow; Best practice - workflow

Workflow
--------

A standard automation workflow balances native module tasks with
`role vbotka.freebsd.iocage`_ ``runner`` tasks to handle operations from base
provisioning to jail orchestration.

First, fetch the required FreeBSD releases and create basejail templates using
either the :ref:`vbotka.freebsd.iocage <ug_module_iocage>` module or role
``runner`` tasks. Customize the templates (via runners, roles, or modules),
then clone and start the target jails.

Once the jails are running, build the inventory using the
:ref:`ug_inventory_iocage` or :ref:`ug_inventory_iocage2` inventory
plugins, or construct it within a playbook by combining file or stat
checks with `ansible.builtin.add_host`_.

.. hint::

   See :ref:`ug_bp_usecases_dynamic_inventory_methods`.

With the inventory established, manage the jails directly using standard
Ansible playbooks. Because the ``iocage`` CLI is extensive and a single module
cannot efficiently cover every edge case, use ``runner`` tasks from the
``iocage`` role for advanced operations, or fall back to
`ansible.builtin.command`_ for non-idempotent actions (such as batch
provisioning with ``--count``).
