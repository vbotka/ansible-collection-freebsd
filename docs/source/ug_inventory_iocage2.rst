.. _ug_inventory_iocage2:

.. index:: single: inventory vbotka.freebsd.iocage2; Inventory iocage2

Inventory vbotka.freebsd.iocage2
--------------------------------

This chapter highlights the core operational, performance, and architectural
differences between the ``iocage`` and ``iocage2`` inventory plugins.

Both plugins share identical configuration options and parameter syntax, making
them drop-in compatible from a configuration standpoint. Switching from
``vbotka.freebsd.iocage`` to ``vbotka.freebsd.iocage2`` requires updating the
``plugin`` option and renaming the inventory configuration file so that it ends
in ``iocage2.yml`` or ``iocage2.yaml``.

.. hint::

   View the documentation from the command line:

   .. code:: console

      (env) > ansible-doc -t inventory vbotka.freebsd.iocage2

Overview
^^^^^^^^

While the ``iocage`` inventory plugin executes the high-level `iocage(8)`_
command-line utility via shell subprocesses, ``iocage2`` communicates directly
with the underlying FreeBSD system using native Python and C bindings
(`filesystems/py-libzfs`_, `sysutils/iocage`_, and FreeBSD ``libc``
`jail_get(2)`_). It runs on the Python interpreter configured or discovered by
Ansible without invoking external binaries on the target host.

Comparison Matrix
^^^^^^^^^^^^^^^^^

+------------------+------------------------------------+----------------------------------------+
| Feature / Aspect | vbotka.freebsd.iocage              | vbotka.freebsd.iocage2                 |
+==================+====================================+========================================+
| Primary Backend  | iocage CLI binary                  | libzfs, iocage_lib & libc jail_get(2)  |
+------------------+------------------------------------+----------------------------------------+
| Execution Method | Multiple CLI subprocesses          | Single inlined engine on target host   |
+------------------+------------------------------------+----------------------------------------+
| Performance      | Slower (per-query CLI calls)       | Fast (direct ZFS & kernel queries)     |
+------------------+------------------------------------+----------------------------------------+
| DHCP / Hooks     | Reads hook files post-discovery    | Reads hooks in-engine; maps ifc & IP   |
+------------------+------------------------------------+----------------------------------------+

Key Differences
^^^^^^^^^^^^^^^

Direct libzfs and Kernel Integration
""""""""""""""""""""""""""""""""""""

``iocage2`` discovers the active iocage ZFS pool and traverses direct
filesystem datasets under ``<pool>/iocage/jails`` via ``libzfs.ZFS()``, loads
jail configuration through ``iocage_lib`` (with ``config.json`` and local ZFS
``org.freebsd.ioc:*`` properties), and queries running jail states and JIDs
directly from the kernel via ``libc`` `jail_get(2)`_. This eliminates CLI
subprocess overhead and fragile stdout parsing over SSH.

Template Discovery
""""""""""""""""""

``iocage2`` implements a multi-tier resolution strategy:

* Checks the ``source_template`` and ``cloned_from`` jail properties.
* Inspects the underlying ZFS dataset ``origin`` snapshot path
  (e.g., ``<pool>/iocage/templates/<template_name>@snap`` or
  ``<pool>/iocage/jails/<jail_name>@snap``).
* Falls back to a ``template=<name>`` tag in the jail's ``notes`` property.

Interface Extraction for DHCP Jails
"""""""""""""""""""""""""""""""""""

When a jail uses DHCP (``ip4_addr: none`` or ``ip4_addr: DHCP``), ``iocage2``
reads the configured ``hooks_results`` files inside the single remote engine
execution using each jail's ZFS mountpoint
(e.g., ``/var/db/dhclient-hook.address.epair0b``):

* Extracts the interface name directly from the hook filename (``epair0b``).
* Populates ``iocage_ip4`` and ``iocage_ip4_dict`` dynamically so
  ``compose`` expressions (such as mapping ``ansible_host`` to ``iocage_ip4``)
  work seamlessly.

.. note::

   The target jail host requires the following ports/packages installed for the
   Python interpreter configured or discovered by Ansible:

   * `filesystems/py-libzfs`_
   * `sysutils/iocage`_

.. seealso::

   * Ansible Galaxy `inventory iocage2`_
