.. _example_016:

016 Multiple inventory constructed
----------------------------------

This example extends :ref:`example_015`.

.. contents::
   :local:
   :depth: 1

.. index::
   single: inventory groups; Example 016
   single: inventory ansible.builtin.constructed; Example 016
   single: inventory vbotka.freebsd.iocage; Example 016
   single: option compose; Example 016
   single: compose; Example 016
   single: option get_properties; Example 016
   single: get_properties; Example 016
   single: option groups; Example 016
   single: groups; Example 016
   single: option keyed_groups; Example 016
   single: keyed_groups; Example 016

Use case
^^^^^^^^

Create inventory groups using the inventory plugin
`ansible.builtin.constructed`_ after loading the inventory plugin
:ref:`vbotka.freebsd.iocage <ug_inventory_iocage>` configuration files.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── hosts
  │   ├── 05_iocage.yml
  │   ├── 06_iocage.yml
  │   └── 99_constructed.yml
  └── pb-test.yml

Synopsis
^^^^^^^^

* Use the inventory plugin :ref:`vbotka.freebsd.iocage <ug_inventory_iocage>`
  to:

  * Retrieve jails from ``iocage_05`` and ``iocage_06``.
  * Create the inventory groups ``test_05`` (``test-511``, ``test-512``,
    ``test-513``) and ``test_06`` (``test-611``, ``test-612``, ``test-613``).

* Use the inventory plugin `ansible.builtin.constructed`_ to:

  * Compose variables (``ansible_host``, ``iocage_tags``, ``release*``).
  * Create the inventory groups ``test`` (names starting with ``'test'``)
    and ``test_up`` (running hosts whose names start with ``'test'``).
  * Create keyed groups ``distro_*``, ``state_*``, and ``vmm_*``.

* Targeting cloned jails in the group ``test``, in the playbook
  ``pb-test.yml``:

  * Display ``iocage_ip4`` and inventory groups.

Requirements
^^^^^^^^^^^^

* :ref:`ug_inventory_iocage`
* Jails created in :ref:`example_013`

Notes
^^^^^

* The inventory files in the directory ``hosts`` are evaluated in alphabetical
  order.

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

hosts
^^^^^

.. literalinclude:: hosts/05_iocage.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: hosts/06_iocage.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: hosts/99_constructed.yml
   :language: yaml+jinja
   :caption:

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

Playbook output - Display groups
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-test.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:
