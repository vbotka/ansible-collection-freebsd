.. _example_442:

442 Connection jailexec instead of SSH
--------------------------------------

This example extends :ref:`example_441`.

.. contents::
   :local:
   :depth: 1

.. index::
   single: jailexec; Example 442
   single: vbotka.freebsd.jailexec; Example 442
   single: connection vbotka.freebsd.jailexec; Example 442
   single: inventory vbotka.freebsd.iocage2; Example 442
   single: inventory ansible.builtin.constructed; Example 442
   single: option compose; Example 442
   single: compose; Example 442
   single: ansible_connection; Example 442
   single: ansible_jail_host; Example 442
   single: ansible_jail_name; Example 442
   single: ansible_jail_privilege_escalation; Example 442
   single: variable iocage_tags; Example 442
   single: iocage_tags; Example 442

Use case
^^^^^^^^

Use the connection plugin :ref:`vbotka.freebsd.jailexec
<ug_connection_jailexec>` instead of the default `ansible.builtin.ssh`_.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── hosts
  │   ├── 05_iocage2.yml
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  └── pb-test.yml

Synopsis
^^^^^^^^

* In the inventory plugins :ref:`vbotka.freebsd.iocage2
  <ug_inventory_iocage2>` and `ansible.builtin.constructed`_:

  * Create a dynamic inventory to connect to the jails via the connection
    plugin :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>`.

* Targeting the jails in the group ``swarm_sw_01``, in the playbook
  ``pb-test.yml``:

  * Display the connection variables.
  * Test the connection to the jails.

Requirements
^^^^^^^^^^^^

* :ref:`ug_connection_jailexec`
* :ref:`ug_inventory_iocage2`
* Jails created in :ref:`example_441`
* Root privileges on the managed nodes

Notes
^^^^^

* The difference in ``hosts/99_constructed.yml`` compared to :ref:`example_441`
  is the following four lines:

  .. code-block:: yaml+jinja

     ansible_connection: "'vbotka.freebsd.jailexec'"
     ansible_jail_host: dict(iocage_properties.notes | regex_findall('(\w+)=([\w\-]+)')).vmm | d('none')
     ansible_jail_name: iocage_jid
     ansible_jail_privilege_escalation: "'sudo'"

.. seealso::

   * Best practice :ref:`ug_bp_connection_jailexec`
   * :ref:`example_050`

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

hosts
^^^^^

.. literalinclude:: hosts/05_iocage2.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: hosts/06_iocage2.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: hosts/99_constructed.yml
   :language: yaml+jinja
   :caption:
   :emphasize-lines: 5-8

.. note::

   * The default for ``ansible_jail_privilege_escalation`` is ``doas``.
   * In FreeBSD, ``doas`` is not installed by default.

Graph
^^^^^

.. literalinclude:: out/out-01.txt
   :language: console
   :caption: (env) > ansible-inventory -i hosts --graph

Jails
^^^^^

.. literalinclude:: out/out-02.txt
   :language: console
   :caption: [iocage_05]# iocage list -l

.. literalinclude:: out/out-03.txt
   :language: console
   :caption: [iocage_06]# iocage list -l

Playbook pb-test.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test.yml
   :language: yaml+jinja

Playbook output - Test jailexec
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-test.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:
