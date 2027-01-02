.. _example_010:

010 Clone base jails and create inventory
-----------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: clones; Example 010
   single: base jails; Example 010
   single: module vbotka.freebsd.iocage; Example 010
   single: inventory vbotka.freebsd.iocage; Example 010
   single: option compose; Example 010
   single: compose; Example 010
   single: option groups; Example 010
   single: groups; Example 010
   single: option keyed_groups; Example 010
   single: keyed_groups; Example 010
   single: iocage_jails; Example 010
   single: iocage_plugins; Example 010
   single: iocage_releases; Example 010
   single: iocage_templates; Example 010

Use case
^^^^^^^^

Fetch releases, create base jails, clone jails from the base jails, and start
the jails. Use the inventory plugin :ref:`vbotka.freebsd.iocage
<ug_inventory_iocage>` to generate the dynamic inventory. Display the created
jails and inventory groups.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── host_vars
  │   ├── iocage_05
  │   │   └── iocage.yml
  │   └── iocage_06
  │       └── iocage.yml
  ├── iocage.ini
  ├── iocage.yml
  ├── pb-iocage-fetch-base-clone-list.yml
  └── pb-test.yml

Synopsis
^^^^^^^^

* Use the playbook ``pb-iocage-fetch-base-clone-list.yml``
  and the module :ref:`vbotka.freebsd.iocage <ug_module_iocage>` to:

  * Fetch releases on the managed nodes.
  * Create a base jail on each managed node.
  * Clone 3 jails from each base jail.
  * Start 1 jail on each managed node.
  * Display lists of releases, plugins, templates, and jails.

* Use the inventory plugin :ref:`vbotka.freebsd.iocage <ug_inventory_iocage>` to:

  * Compose variables and create inventory groups.

* Targeting the cloned jails in the group ``test``, use the playbook
  ``pb-test.yml`` to:

  * Display jails and composed variables.
  * Display groups.

Requirements
^^^^^^^^^^^^

* :ref:`ug_module_iocage`
* :ref:`ug_inventory_iocage`
* Activated `iocage(8)`_ installation
* Root privileges on the managed nodes

Notes
^^^^^

Fetching a release is time-consuming. You can optionally fetch releases
manually before running the playbook. For example:

.. code-block:: console

   [iocage_05]# iocage fetch
   [0] 13.4-RELEASE
   [1] 13.5-RELEASE
   [2] 14.1-RELEASE (EOL)
   [3] 14.2-RELEASE

   Type the number of the desired RELEASE
   Press [Enter] to fetch the default selection: (14.2-RELEASE)
   Type EXIT to quit: 3
   Fetching: 14.2-RELEASE

   Extracting: base.txz...
   Extracting: lib32.txz...
   Extracting: src.txz...

   * Updating 14.2-RELEASE to the latest patch level...
   Looking up update.FreeBSD.org mirrors... 3 mirrors found.
   Fetching metadata signature for 14.2-RELEASE from update2.freebsd.org... done.
   Fetching metadata index... done.
   Inspecting system... done.
   Preparing to download files... done.
   The following files will be removed as part of updating to
   14.2-RELEASE-p3:
   /etc/ssl/certs/08063a00.0
   /etc/ssl/certs/18856ac4.0
   /etc/ssl/certs/57bcb2da.0
   ...

.. seealso::

   * `Fetch a Release`_
   * `Create a Jail`_
   * `Start, Stop, or Restart a Jail`_
   * `Listing Jails`_

.. hint::

   If `iocage list is slow`_, use the cache. See :ref:`example_014`.

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/iocage_05/iocage.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/iocage.yml
   :language: yaml+jinja
   :caption:

Playbook pb-iocage-fetch-base-clone-list.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-iocage-fetch-base-clone-list.yml
   :language: yaml+jinja

Playbook output - Fetch, create, clone, and start
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-iocage-fetch-base-clone-list.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Jails
^^^^^

.. literalinclude:: out/out-02.txt
   :language: console
   :caption: [iocage_05]# iocage list -l

.. literalinclude:: out/out-03.txt
   :language: console
   :caption: [iocage_06]# iocage list -l

Inventory iocage.yml
^^^^^^^^^^^^^^^^^^^^

The inventory file ``iocage.yml`` targets jails on ``iocage_05``:

.. literalinclude:: iocage.yml
   :language: yaml+jinja
   :emphasize-lines: 2

.. seealso::

   * `Inventory plugin ansible.builtin.constructed`_

Playbook pb-test.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test.yml
   :language: yaml+jinja

Playbook output - Display groups
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.yml pb-test.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:
