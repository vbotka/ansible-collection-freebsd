.. _example_501:

501 iocage host
---------------

.. contents::
   :local:
   :depth: 2

.. index::
   single: postinstall; Example 501
   single: role vbotka.freebsd.postinstall; Example 501
   single: vbotka.freebsd.postinstall; Example 501
   single: network; Example 501
   single: role vbotka.freebsd.network; Example 501
   single: vbotka.freebsd.network; Example 501
   single: ZFS; Example 501
   single: role vbotka.freebsd.zfs; Example 501
   single: vbotka.freebsd.zfs; Example 501
   single: community.general.zfs; Example 501
   single: community.general.zfs_facts; Example 501
   single: community.general.zpool; Example 501
   single: community.general.zpool_facts; Example 501
   single: module community.general.zfs; Example 501
   single: module community.general.zfs_facts; Example 501
   single: module community.general.zpool; Example 501
   single: module community.general.zpool_facts; Example 501
   single: role vbotka.freebsd.iocage; Example 501
   single: vbotka.freebsd.iocage; Example 501
   single: iocage activate; Example 501
   single: activate iocage; Example 501
   single: iocage sanity; Example 501
   single: .login_conf; Example 501
   single: /boot/loader.conf; Example 501

Use case
^^^^^^^^

Configure `iocage(8)`_ hosts.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── group_vars
  │   ├── all
  │   │   └── common.yml
  │   └── iocage
  │       ├── loader.yml
  │       ├── login.yml
  │       └── packages.yml
  ├── host_vars
  │   ├── iocage_05
  │   │   ├── iocage.yml
  │   │   ├── network.yml
  │   │   └── zfs.yml
  │   └── iocage_06
  │       ├── iocage.yml
  │       ├── network.yml
  │       └── zfs.yml
  ├── iocage.ini
  ├── pb-all.yml
  ├── pb-iocage.yml
  ├── pb-loader.yml
  ├── pb-login.yml
  ├── pb-network.yml
  ├── pb-packages.yml
  └── pb-zfs.yml

Synopsis
^^^^^^^^

* On the managed nodes:

  * Configure ``/home/admin/.login_conf`` (``pb-login.yml``).
  * Install packages (``pb-packages.yml``).
  * Configure ``/boot/loader.conf`` (``pb-loader.yml``).
  * Configure the network (``pb-network.yml``).
  * Create ZFS pools and datasets (``iocage`` on ``iocage_05``, ``zroot`` on
    ``iocage_06``) (``pb-zfs.yml``).
  * Activate `iocage(8)`_ on the ZFS pools (``pb-iocage.yml``).
  * Manually fetch a FreeBSD release using ``iocage fetch``.
  * Run the ``iocage`` sanity test (``pb-iocage.yml``).

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.iocage`_
* Role `vbotka.freebsd.network`_
* Role `vbotka.freebsd.postinstall`_
* Role `vbotka.freebsd.zfs`_
* Root privileges on the managed nodes

Notes
^^^^^

* The role `vbotka.freebsd.postinstall`_ is used to:

  * Configure ``/home/admin/.login_conf``.
  * Install packages.
  * Configure ``/boot/loader.conf``.

* The firewall is configured separately (see :ref:`example_370` and
  :ref:`example_440`).

.. note::

   | `vbotka.freebsd.iocage`_ is the role **iocage** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_iocage`_ is the role **freebsd_iocage** in the namespace `vbotka`_.
   | `vbotka.freebsd.network`_ is the role **network** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_network`_ is the role **freebsd_network** in the namespace `vbotka`_.
   | `vbotka.freebsd.postinstall`_ is the role **postinstall** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_postinstall`_ is the role **freebsd_postinstall** in the namespace `vbotka`_.
   | `vbotka.freebsd.zfs`_ is the role **zfs** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_zfs`_ is the role **freebsd_zfs** in the namespace `vbotka`_.

.. seealso::

   * Forum `pf and bridge`_
   * man `if_bridge(4)`_
   * `Changing how I use IP address with FreeBSD's vnet`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

group_vars
^^^^^^^^^^

.. literalinclude:: group_vars/all/common.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/iocage/loader.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/iocage/login.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/iocage/packages.yml
   :language: yaml+jinja
   :caption:

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/iocage_05/iocage.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_05/network.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_05/zfs.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/iocage.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/network.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/zfs.yml
   :language: yaml+jinja
   :caption:

.. hint::

   Destroy the GPT tables on the disks you want to create the pool from. For
   example::

     [iocage_04]# gpart destroy -F ada2
     [iocage_04]# gpart destroy -F ada3

   Otherwise, you will see the warnings below in dmesg::

     GEOM: ada2: the primary GPT table is corrupt or invalid.
     GEOM: ada2: using the secondary instead -- recovery strongly advised.
     GEOM: ada3: the primary GPT table is corrupt or invalid.
     GEOM: ada3: using the secondary instead -- recovery strongly advised.

   There is no reason to have GPT tables if whole disks are dedicated
   to a pool::

     [iocage_04]# zpool status iocage
       pool: iocage
      state: ONLINE
     config:

             NAME        STATE     READ WRITE CKSUM
             iocage      ONLINE       0     0     0
               ada2      ONLINE       0     0     0
               ada3      ONLINE       0     0     0

     errors: No known data errors

Playbooks
^^^^^^^^^

.. literalinclude:: pb-login.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: pb-packages.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: pb-loader.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: pb-network.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: pb-zfs.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: pb-iocage.yml
   :language: yaml+jinja
   :caption:

Playbooks output
^^^^^^^^^^^^^^^^

Configure /home/admin/.login_conf
"""""""""""""""""""""""""""""""""

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-login.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Install packages
""""""""""""""""

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-packages.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

.. _example_501_loader:

Configure /boot/loader.conf
"""""""""""""""""""""""""""

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-loader.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:

.. note::

   Reboot if you see this message::

     [MESSAGE] Reboot to activate configuration in /boot/loader.conf

Configure network
"""""""""""""""""

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-network.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Configure ZFS
"""""""""""""

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-zfs.yml

.. literalinclude:: out/out-06.txt
   :language: yaml+jinja
   :force:

Activate iocage
"""""""""""""""

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t freebsd_iocage_activate \
                            -e freebsd_iocage_activate=true \
                            pb-iocage.yml

.. literalinclude:: out/out-07.txt
   :language: yaml+jinja
   :force:

Fetch release
"""""""""""""

Fetch a release. For example:

.. literalinclude:: out/out-08.txt
   :language: console

iocage sanity test
""""""""""""""""""

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -t freebsd_iocage_sanity pb-iocage.yml

.. literalinclude:: out/out-09.txt
   :language: yaml+jinja
   :force:

All playbooks
^^^^^^^^^^^^^

.. literalinclude:: pb-all.yml
   :language: yaml+jinja
   :caption:

All playbooks output
^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ANSIBLE_DISPLAY_OK_HOSTS=false ansible-playbook -i iocage.ini pb-all.yml

.. literalinclude:: out/out-10.txt
   :language: yaml+jinja
   :force:
