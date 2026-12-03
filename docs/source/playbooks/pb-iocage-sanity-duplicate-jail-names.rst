.. _ug_pb-iocage-sanity-duplicate-jail-names:

pb_iocage_sanity_duplicate_jail_names
-------------------------------------

.. contents::
   :local:
   :depth: 3

.. index::
   single: pb_iocage_sanity_duplicate_jail_names.yml; pb_iocage_sanity_duplicate_jail_names
   single: sanity check; pb_iocage_sanity_duplicate_jail_names
   single: duplicate inventory hosts; pb_iocage_sanity_duplicate_jail_names
   single: filter vbotka.freebsd.iocage; pb_iocage_sanity_duplicate_jail_names

Synopsis
^^^^^^^^

This playbook finds and displays duplicate jail names across all ``iocage``
hosts.

.. hint::

   Search ``pb_iocage_sanity_duplicate_jail_names.yml`` in :ref:`genindex` for
   available examples.

.. seealso::

   * :ref:`Example_523`
   * :ref:`ug_qa_inventory_flat`

Example
^^^^^^^

Jails
"""""

.. code-block:: bash
   :caption: [iocage_05]# iocage list -l

   +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
   | JID |    NAME     | BOOT | STATE | TYPE |     RELEASE     |          IP4          | IP6 |   TEMPLATE    | BASEJAIL |
   +=====+=============+======+=======+======+=================+=======================+=====+===============+==========+
   | 1   | repos       | on   | up    | jail | 14.5-RELEASE-p1 | vnet0|172.16.95.21/24 | -   | ansible-repos | no       |
   +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
   | 2   | repos-devel | on   | up    | jail | 14.5-RELEASE-p1 | vnet0|172.16.95.22/24 | -   | ansible-repos | no       |
   +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+


.. code-block:: bash
   :caption: [iocage_06]# iocage list -l

   +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
   | JID |    NAME     | BOOT | STATE | TYPE |     RELEASE     |          IP4          | IP6 |   TEMPLATE    | BASEJAIL |
   +=====+=============+======+=======+======+=================+=======================+=====+===============+==========+
   | 1   | repos       | on   | up    | jail | 15.1-RELEASE-p1 | vnet0|172.16.99.21/24 | -   | ansible-repos | no       |
   +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
   | 2   | repos-devel | on   | up    | jail | 15.1-RELEASE-p1 | vnet0|172.16.99.22/24 | -   | ansible-repos | no       |
   +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+

Inventory iocage.ini
""""""""""""""""""""

.. code-block:: ini

   [iocage]
   iocage_05
   iocage_06

   [iocage:vars]
   ansible_user=admin
   ansible_become=true
   ansible_python_interpreter=auto_silent

Playbook output - Find duplicate jail names
"""""""""""""""""""""""""""""""""""""""""""

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb_iocage_sanity_duplicate_jail_names.yml

.. code-block:: yaml+jinja
   :force:

   PLAY [Find duplicate jail names across iocage hosts.] **************************************************************

   TASK [Get list of jails.] ******************************************************************************************
   ok: [iocage_06]
   ok: [iocage_05]

   TASK [Parse jails.] ************************************************************************************************
   ok: [iocage_05]
   ok: [iocage_06]

   TASK [Display duplicate jail names.] *******************************************************************************
   ok: [iocage_05] =>
     duplicate_jails:
       - repos
       - repos-devel
   ok: [iocage_06] =>
     duplicate_jails:
       - repos
       - repos-devel

   PLAY RECAP *********************************************************************************************************
   iocage_05                  : ok=3    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
   iocage_06                  : ok=3    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
