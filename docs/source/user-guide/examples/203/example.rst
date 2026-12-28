.. _example_203:

203 Create DHCP jails with auto UUID and iocage_tags
----------------------------------------------------

This example extends :ref:`example_202`.

.. contents::
   :local:
   :depth: 1

.. index::
   single: swarms; Example 203
   single: template ansible-client; Example 203
   single: ansible-client; Example 203
   single: DHCP; Example 203
   single: property notes; Example 203
   single: notes; Example 203
   single: inventory vbotka.freebsd.iocage2; Example 203
   single: inventory ansible.builtin.constructed; Example 203
   single: module vbotka.freebsd.iocage; Example 203
   single: module ansible.builtin.command; Example 203
   single: filter vbotka.freebsd.project; Example 203
   single: pb_iocage_ansible_clients.yml; Example 203
   single: option compose; Example 203
   single: compose; Example 203
   single: option groups; Example 203
   single: groups; Example 203
   single: option keyed_groups; Example 203
   single: keyed_groups; Example 203
   single: option get_properties; Example 203
   single: get_properties; Example 203
   single: option hooks_results; Example 203
   single: hooks_results; Example 203
   single: variable iocage_hooks; Example 203
   single: iocage_hooks; Example 203
   single: variable iocage_properties; Example 203
   single: iocage_properties; Example 203
   single: variable iocage_tags; Example 203
   single: iocage_tags; Example 203
   single: option iocage --count; Example 203
   single: option iocage --short; Example 203
   single: option iocage --template; Example 203

Use case
^^^^^^^^

**Automatically generated UUID**

Automatically generate ``UUID`` names for jails. On each iocage host, create
three jails from the template ``ansible-client``:

.. code-block:: yaml

   swarms:
     sw_01:
       count: 3
       template: ansible-client

The module :ref:`vbotka.freebsd.iocage <ug_module_iocage>` does not work with
multiple names. Use the module `ansible.builtin.command`_ instead. If ``UUID``
is generated automatically, such a task is not idempotent anyway. For example:

.. code-block:: console

   shell> iocage create --short --template ansible-client --count 3 dhcp=1 vnet=1 notes="vmm=iocage_01 swarm=sw_01"
   shell> iocage start cd31c2a2 d254f889 158ef36d

**The variable iocage_tags**

In the inventory plugin, `compose`_ the variable ``iocage_tags``:

.. code-block:: yaml

   iocage_tags: dict(iocage_properties.notes | regex_findall('(\\w+)=([\\w\\-,]+)'))

For example:

.. code-block:: yaml

   iocage_tags:
     vmm: iocage_01
     swarm: sw_01

Create groups from ``iocage_tags``:

.. code-block:: yaml

   keyed_groups:
     - prefix: swarm
       key: iocage_tags.swarm
     - prefix: vmm
       key: iocage_tags.vmm

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── group_vars
  │   └── all
  │       └── iocage.yml
  ├── hosts
  │   ├── 05_iocage2.yml
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── iocage.ini
  └── pb-test.yml

Synopsis
^^^^^^^^

* On the managed nodes, in the playbook
  :ref:`ug_pb-iocage-ansible-clients`:

  * Create and start swarms.

* In the inventory plugin :ref:`vbotka.freebsd.iocage2
  <ug_inventory_iocage2>`:

  * Compose the dictionary ``iocage_tags``.
  * Create inventory groups ``test_05`` and ``test_06``.

* In the inventory plugin `ansible.builtin.constructed`_:

  * Compose ``ansible_host`` from ``iocage_hooks.0``.
  * Create the inventory group ``test`` and keyed groups ``swarm_*`` and
    ``vmm_*``.

* Targeting the jails in the group ``test``, in the playbook
  ``pb-test.yml``:

  * Display jails and selected variables.

Requirements
^^^^^^^^^^^^

* Playbook :ref:`ug_pb-iocage-ansible-clients`
* :ref:`ug_module_iocage`
* :ref:`ug_inventory_iocage2`
* :ref:`ug_filter_project`
* Templates created in :ref:`example_202`
* Root privileges on the managed nodes

Notes
^^^^^

* In ``group_vars/all/iocage.yml``, the filter
  :ref:`vbotka.freebsd.project <ug_filter_project>` reshapes ``swarms`` into
  ``vmm_swarms`` for the playbook :ref:`ug_pb-iocage-ansible-clients`.
* The ``swarms`` tasks use `ansible.builtin.command`_ with ``iocage(8)``
  because the :ref:`vbotka.freebsd.iocage <ug_module_iocage>` module does not
  handle multiple auto-generated ``UUID`` names in a single call.

.. seealso::

   * `binary iocage`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

hosts
^^^^^

.. literalinclude:: hosts/05_iocage2.yml
   :language: yaml+jinja
   :caption:
   :emphasize-lines: 4-6,8

.. literalinclude:: hosts/06_iocage2.yml
   :language: yaml+jinja
   :caption:
   :emphasize-lines: 4-6,8

.. literalinclude:: hosts/99_constructed.yml
   :language: yaml+jinja
   :caption:
   :emphasize-lines: 3

.. note::

   * The option ``get_properties: true`` is needed to get the dictionary
     ``iocage_properties``.
   * The option ``hooks_results`` is needed to get the list ``iocage_hooks``.

group_vars
^^^^^^^^^^

.. literalinclude:: group_vars/all/iocage.yml
   :language: yaml+jinja
   :caption:

Playbook output - Create swarms
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t swarm -e swarm=true \
                            vbotka.freebsd.pb_iocage_ansible_clients.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:

Graph
^^^^^

.. code-block:: console

   (env) > ansible-inventory -i hosts --graph

.. literalinclude:: out/out-04.txt
   :language: console

Jails
^^^^^

.. literalinclude:: out/out-05.txt
   :language: console
   :caption: [iocage_05]# iocage list -l

.. literalinclude:: out/out-06.txt
   :language: console
   :caption: [iocage_06]# iocage list -l

Playbook pb-test.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test.yml
   :language: yaml+jinja

Playbook output - Display variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-test.yml

.. literalinclude:: out/out-07.txt
   :language: yaml+jinja
   :force:

.. hint::

   The command below stops and destroys the jails in ``swarms``::

     (env) > ansible-playbook -i iocage.ini \
                              -t swarm_destroy -e swarm_destroy=true \
                              vbotka.freebsd.pb_iocage_ansible_clients.yml
