.. _example_204:

204 Create DHCP jails with auto UUID and iocage_tags v2
-------------------------------------------------------

This example extends :ref:`example_203`.

.. contents::
   :local:
   :depth: 1

.. index::
   single: swarms; Example 204
   single: template ansible-client; Example 204
   single: ansible-client; Example 204
   single: DHCP; Example 204
   single: property notes; Example 204
   single: notes; Example 204
   single: filter vbotka.freebsd.iocage; Example 204
   single: inventory vbotka.freebsd.iocage2; Example 204
   single: inventory ansible.builtin.constructed; Example 204
   single: module ansible.builtin.command; Example 204
   single: pb-iocage-ansible-clients-v2.yml; Example 204
   single: option get_properties; Example 204
   single: get_properties; Example 204
   single: option hooks_results; Example 204
   single: hooks_results; Example 204
   single: option compose; Example 204
   single: compose; Example 204
   single: option groups; Example 204
   single: groups; Example 204
   single: option keyed_groups; Example 204
   single: keyed_groups; Example 204
   single: option iocage --count; Example 204
   single: option iocage --short; Example 204
   single: option iocage --template; Example 204
   single: variable iocage_jails; Example 204
   single: iocage_jails; Example 204
   single: variable iocage_hooks; Example 204
   single: iocage_hooks; Example 204
   single: variable iocage_properties; Example 204
   single: iocage_properties; Example 204
   single: variable iocage_tags; Example 204
   single: iocage_tags; Example 204

Use case
^^^^^^^^

Instead of using the module :ref:`vbotka.freebsd.iocage <ug_module_iocage>`,
create the variable ``iocage_jails`` using the filter
:ref:`vbotka.freebsd.iocage <ug_filter_iocage>`:

.. literalinclude:: pb-iocage-ansible-clients-v2/iocage_jails.yml
   :language: yaml+jinja
   :caption:

**Test filter vbotka.freebsd.iocage**

Given the input ``vars/iocage_datasets.yml``:

.. literalinclude:: vars/iocage_datasets.yml
   :language: yaml+jinja

The playbook ``pb-test-filter.yml``:

.. literalinclude:: pb-test-filter.yml
   :language: yaml+jinja

outputs:

.. literalinclude:: out/out-pb-test-filter.txt
   :language: yaml+jinja
   :force:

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
  ├── pb-iocage-ansible-clients-v2
  │   ├── iocage_jails.yml
  │   ├── swarm_destroy.yml
  │   └── swarm.yml
  ├── pb-iocage-ansible-clients-v2.yml
  ├── pb-test.yml
  ├── pb-test-filter.yml
  └── vars
      └── iocage_datasets.yml

Synopsis
^^^^^^^^

* In the playbook ``pb-test-filter.yml``, test the filter
  :ref:`vbotka.freebsd.iocage <ug_filter_iocage>`.

* On the managed nodes, in the playbook ``pb-iocage-ansible-clients-v2.yml``:

  * Run `iocage(8)`_ via `ansible.builtin.command`_ and parse the output
    with the filter :ref:`vbotka.freebsd.iocage <ug_filter_iocage>` to build
    ``iocage_jails``.
  * Create and start jails.
  * Optionally, stop and destroy the jails.

* In the inventory plugins :ref:`vbotka.freebsd.iocage2
  <ug_inventory_iocage2>` and `ansible.builtin.constructed`_:

  * Compose ``iocage_tags`` and ``ansible_host``.
  * Create inventory groups ``test_05``, ``test_06``, ``test``, ``swarm_*``,
    and ``vmm_*``.

* Targeting the jails in the group ``test``, in the playbook
  ``pb-test.yml``:

  * Display jails and selected variables.

Requirements
^^^^^^^^^^^^

* :ref:`ug_filter_iocage`
* :ref:`ug_inventory_iocage2`
* Templates created in :ref:`example_202`
* Root privileges on the managed nodes

Notes
^^^^^

* This example doesn't need the filters :ref:`project <ug_filter_project>` or
  :ref:`combine_properties <ug_filter_combine_properties>` because the
  variables are created from Jinja expressions.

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

Playbook pb-iocage-ansible-clients-v2.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-iocage-ansible-clients-v2.yml
   :language: yaml+jinja

Playbook output - Create swarms
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t swarm -e swarm=true \
                            -e debug=true \
                            pb-iocage-ansible-clients-v2.yml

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
                              pb-iocage-ansible-clients-v2.yml
