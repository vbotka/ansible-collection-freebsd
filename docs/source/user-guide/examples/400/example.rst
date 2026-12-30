.. _example_400:

400 Configure ZFS
-----------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: ZFS; Example 400
   single: role vbotka.freebsd.postinstall; Example 400
   single: vbotka.freebsd.postinstall; Example 400
   single: role vbotka.freebsd.zfs; Example 400
   single: vbotka.freebsd.zfs; Example 400
   single: community.general.zfs; Example 400
   single: community.general.zfs_facts; Example 400
   single: community.general.zpool; Example 400
   single: community.general.zpool_facts; Example 400
   single: module community.general.zfs; Example 400
   single: module community.general.zfs_facts; Example 400
   single: module community.general.zpool; Example 400
   single: module community.general.zpool_facts; Example 400
   single: /etc/sysctl.conf; Example 400
   single: vfs.zfs.prefetch.disable; Example 400

Use case
^^^^^^^^

Use the role `vbotka.freebsd.zfs`_ to configure `ZFS`_ pools and datasets.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── host_vars
  │   ├── iocage_05
  │   │   ├── sysctl.yml
  │   │   └── zfs.yml
  │   └── iocage_06
  │       ├── sysctl.yml
  │       └── zfs.yml
  ├── iocage.ini
  ├── pb-sysctl.yml
  └── pb-zfs.yml

Synopsis
^^^^^^^^

* On the managed nodes:

  * In the playbook ``pb-sysctl.yml``, import ``sysctl`` from the role
    `vbotka.freebsd.postinstall`_ to configure kernel settings in
    ``/etc/sysctl.conf``.

  * In the playbook ``pb-zfs.yml``, use the role `vbotka.freebsd.zfs`_ to:

    * Create `ZFS pools`_.
    * Create and mount `ZFS datasets`_.
    * Optionally display variables (``fzfs_debug``), list pools
      (``fzfs_facts_pools``), and list datasets (``fzfs_facts_ds``).

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.zfs`_
* Role `vbotka.freebsd.postinstall`_
* Root privileges on the managed nodes

Notes
^^^^^

* The role `vbotka.freebsd.postinstall`_ is used to configure
  ``/etc/sysctl.conf``.

.. note::

   | `vbotka.freebsd.zfs`_ is the role **zfs** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_zfs`_ is the role **freebsd_zfs** in the namespace `vbotka`_.

.. seealso::

   * `ZFS`_
   * `The Z File System (ZFS)`_
   * `FreeBSD Wiki ZFS`_
   * `FreeBSD Wiki Category ZFS`_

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

.. literalinclude:: host_vars/iocage_05/sysctl.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_05/zfs.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/sysctl.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/zfs.yml
   :language: yaml+jinja
   :caption:

Playbook pb-sysctl.yml
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-sysctl.yml
   :language: yaml+jinja

Playbook output - sysctl.conf
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-sysctl.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook pb-zfs.yml
^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-zfs.yml
   :language: yaml+jinja

Playbook output - Display variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -t fzfs_debug -e fzfs_debug=true pb-zfs.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Playbook output - Configure ZFS
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-zfs.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:

Playbook output - List pools
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t fzfs_facts_pools -e fzfs_debug=true \
                            pb-zfs.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Playbook output - List datasets
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t fzfs_facts_ds -e fzfs_facts_ds=true -e fzfs_debug=true \
                            pb-zfs.yml

.. literalinclude:: out/out-05.txt
   :language: yaml+jinja
   :force:

.. seealso::

   :ref:`ug_qa_iocage_storage_structure`
