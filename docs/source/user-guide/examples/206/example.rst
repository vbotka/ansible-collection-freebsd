.. _example_206:

206 Create DHCP and fixed IP jails
----------------------------------

This example extends :ref:`example_203`.

.. contents::
   :local:
   :depth: 1

.. index::
   single: clones; Example 206
   single: clones create from templates; Example 206
   single: swarms; Example 206
   single: swarms destroy; Example 206
   single: swarms create from templates; Example 206
   single: pb_iocage_ansible_clients.yml; Example 206
   single: template ansible-client; Example 206
   single: ansible-client; Example 206
   single: DHCP; Example 206
   single: property notes; Example 206
   single: notes; Example 206
   single: inventory vbotka.freebsd.iocage2; Example 206
   single: inventory ansible.builtin.constructed; Example 206
   single: module vbotka.freebsd.iocage; Example 206
   single: module ansible.builtin.command; Example 206
   single: option inventory_hostname_tag; Example 206
   single: inventory_hostname_tag; Example 206
   single: alias; Example 206
   single: option compose; Example 206
   single: compose; Example 206
   single: option groups; Example 206
   single: groups; Example 206
   single: option keyed_groups; Example 206
   single: keyed_groups; Example 206
   single: option get_properties; Example 206
   single: get_properties; Example 206
   single: option hooks_results; Example 206
   single: hooks_results; Example 206
   single: option iocage --count; Example 206
   single: option iocage --short; Example 206
   single: option iocage --template; Example 206
   single: variable iocage_hooks; Example 206
   single: iocage_hooks; Example 206
   single: variable iocage_properties; Example 206
   single: iocage_properties; Example 206
   single: variable iocage_tags; Example 206
   single: iocage_tags; Example 206

Use case
^^^^^^^^

In the inventory plugin :ref:`vbotka.freebsd.iocage2 <ug_inventory_iocage2>`
configuration file, use the option ``hooks_results`` to get the DHCP IP address:

.. code-block:: yaml+jinja

   hooks_results:
     - /var/db/dhclient-hook.address.epair0b

It will silently fail in jails with fixed IP addresses. If the item fails, the
result is the dash character '-':

.. code-block:: yaml

   iocage_hooks:
     - '-'

This use case demonstrates the advantage of silently ignoring failed items over
potential explicit error handling. Let the option ``compose`` pick what is
needed:

.. code-block:: yaml+jinja

   compose:
     ansible_host: (iocage_hooks.0 == '-') | ternary(iocage_ip4, iocage_hooks.0)

**Fixed IP**

Create one jail with a fixed IP:

.. code-block:: yaml

   clones:
     test-161:
       notes: alias=test_611
       swarm: sw_01
       clone_from: ansible-client
       properties:
         vnet: 1
         ip4_addr: 'vnet0|172.16.99.211/24'
         defaultrouter: '172.16.99.1'

**Automatically generated UUID**

Create two more DHCP jails with generated UUIDs:

.. code-block:: yaml+jinja

   swarms:
     sw_01:
       count: 3
       template: ansible-client
       class: [test]
       properties:
         bpf: 1
         dhcp: 1
         vnet: 1

.. note::

   In the playbook :ref:`ug_pb-iocage-ansible-clients`, the attribute ``count``
   is the total number of jails in the ``swarm``. Because the jail ``test-161``
   belongs to the swarm ``sw_01``, set ``count: 3`` to create two more jails in
   this swarm.

The :ref:`module vbotka.freebsd.iocage <ug_module_iocage>` does not work with
multiple names. Use ``ansible.builtin.command`` instead. Such a task is not
idempotent anyway if the ``UUID`` is generated automatically. Example commands:

.. code-block:: console

   shell> iocage create --short --template ansible-client --count 2 bpf=1 dhcp=1 vnet=1 notes="vmm=iocage_06 class=test swarm=sw_01"
   shell> iocage start 0f7541de 1be5e937

**The variable iocage_tags**

The inventory plugin composes the variable ``iocage_tags``:

.. code-block:: yaml+jinja

   iocage_tags: dict(iocage_properties.notes | regex_findall('(\\w+)=([\\w\\-,]+)'))

For example:

.. code-block:: yaml+jinja

   iocage_tags:
     vmm: iocage_06
     swarm: sw_01

In the inventory plugin, this dictionary is used to create groups:

.. code-block:: yaml+jinja

   keyed_groups:
     - prefix: vmm
       key: iocage_tags.vmm
     - prefix: swarm
       key: iocage_tags.swarm

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── hosts
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── host_vars
  │   └── iocage_06
  │       └── iocage.yml
  ├── iocage.ini
  └── pb-test.yml

Synopsis
^^^^^^^^

* On the managed nodes, in the playbook
  :ref:`ug_pb-iocage-ansible-clients`:

  * Use :ref:`ug_module_iocage` to create and start one jail with a fixed IP.
  * Use ``ansible.builtin.command`` to create and start two DHCP jails with
    generated UUIDs.

* In the inventory plugins :ref:`vbotka.freebsd.iocage2
  <ug_inventory_iocage2>` and `ansible.builtin.constructed`_:

  * Retrieve ``hooks_results`` and compose ``iocage_tags`` and
    ``ansible_host``.
  * Create inventory groups ``test_06``, ``test``, ``vmm_*``, and
    ``swarm_*``.

* Targeting the jails in the group ``test``, in the playbook
  ``pb-test.yml``:

  * Display jails, ``ansible_host``, ``iocage_tags``, ``iocage_hooks``, and
    inventory groups.
  * Test the connection to the jails.

Requirements
^^^^^^^^^^^^

* Playbook :ref:`ug_pb-iocage-ansible-clients`
* :ref:`ug_module_iocage`
* :ref:`ug_inventory_iocage2`
* Templates created in :ref:`example_202`
* Root privileges on the managed nodes

Notes
^^^^^

* The dash ``'-'`` is used in `binary iocage`_ to represent a missing
  value. See, for example:

  * `ioc_list.py#L258`_

  * `ioc_list.py#L275`_

* The inventory plugin :ref:`vbotka.freebsd.iocage2
  <ug_inventory_iocage2>` uses this convention too::

    if iocage_ip4_dict['ip4']:
        iocage_ip4 = ','.join([d['ip'] for d in iocage_ip4_dict['ip4']])
    else:
        iocage_ip4 = '-'

.. seealso::

   * `binary iocage`_

Templates
^^^^^^^^^

.. code-block:: console

   [iocage_06]# iocage list -lt

.. literalinclude:: out/out-01.txt
   :language: console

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

.. literalinclude:: hosts/06_iocage2.yml
   :language: yaml+jinja
   :caption:
   :emphasize-lines: 5

.. literalinclude:: hosts/99_constructed.yml
   :language: yaml+jinja
   :caption:
   :emphasize-lines: 3

.. note::

   The option ``get_properties: true`` is needed to `compose`_ the dictionary
   ``iocage_tags``.

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/iocage_06/iocage.yml
   :language: yaml+jinja
   :caption:

Create and start clones
^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t clone -e clone=true \
                            -e debug=true \
                            vbotka.freebsd.pb_iocage_ansible_clients.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Create and start swarms
^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t swarm -e swarm=true \
                            -e debug=true \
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

Playbook pb-test.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test.yml
   :language: yaml+jinja

Playbook output - Display variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-test.yml

.. literalinclude:: out/out-06.txt
   :language: yaml+jinja
   :force:

.. hint::

   The command below stops and destroys the jails in ``swarms``::

     (env) > ansible-playbook -i iocage.ini \
                              -t swarm_destroy -e swarm_destroy=true \
                              vbotka.freebsd.pb_iocage_ansible_clients.yml
