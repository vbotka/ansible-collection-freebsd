.. _example_360:

360 Configure bridge
--------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: network; Example 360
   single: bridge; Example 360
   single: role vbotka.freebsd.network; Example 360
   single: vbotka.freebsd.network; Example 360
   single: role vbotka.freebsd.postinstall; Example 360
   single: vbotka.freebsd.postinstall; Example 360
   single: /boot/loader.conf; Example 360
   single: if_bridge_load; Example 360
   single: fn_cloned_interfaces; Example 360
   single: fn_ifconfig_bridge0; Example 360
   single: pb-loader.yml; Example 360
   single: pb-network.yml; Example 360

Use case
^^^^^^^^

Use the roles `vbotka.freebsd.postinstall`_ and `vbotka.freebsd.network`_ to
configure network bridges.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── host_vars
  │   ├── iocage_05
  │   │   ├── loader.yml
  │   │   └── network.yml
  │   └── iocage_06
  │       ├── loader.yml
  │       └── network.yml
  ├── iocage.ini
  ├── pb-loader.yml
  └── pb-network.yml

Synopsis
^^^^^^^^

* On the managed nodes:

  * In the playbook ``pb-loader.yml``, import ``loader`` from the role
    `vbotka.freebsd.postinstall`_ to configure ``if_bridge_load`` in
    ``/boot/loader.conf``.

  * In the playbook ``pb-network.yml``, use the role
    `vbotka.freebsd.network`_ to configure ``bridge0`` in ``/etc/rc.conf``
    and bring up the bridge interface.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.network`_
* Role `vbotka.freebsd.postinstall`_
* Root privileges on the managed nodes

Notes
^^^^^

* Importing ``tasks_from: loader`` in ``pb-loader.yml`` runs only the
  ``/boot/loader.conf`` tasks from `vbotka.freebsd.postinstall`_ without
  executing the rest of the role.

* Setting ``if_bridge_load="YES"`` in ``/boot/loader.conf`` ensures the
  ``if_bridge`` kernel module is loaded at boot.

* In ``host_vars/*/network.yml``, ``fn_debug: true`` enables role debug
  output, and each host attaches its physical interface (``re0`` on
  ``iocage_05``, ``em0`` on ``iocage_06``) to ``bridge0``.

.. note::

   | `vbotka.freebsd.network`_ is the role **network** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_network`_ is the role **freebsd_network** in the namespace `vbotka`_.

.. seealso::

   * `FreeBSD Handbook 7. Network`_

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

.. literalinclude:: host_vars/iocage_05/loader.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_05/network.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/loader.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/network.yml
   :language: yaml+jinja
   :caption:

Playbook pb-loader.yml
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-loader.yml
   :language: yaml+jinja

Playbook output - Configure loader.conf
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-loader.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook pb-network.yml
^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-network.yml
   :language: yaml+jinja

Playbook output - Configure network
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-network.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Result
^^^^^^

.. literalinclude:: out/out-03.txt
   :language: console
   :caption: [iocage_05]# ifconfig bridge0

.. literalinclude:: out/out-04.txt
   :language: console
   :caption: [iocage_06]# ifconfig bridge0

.. note::

   * MAC addresses are sanitized.
