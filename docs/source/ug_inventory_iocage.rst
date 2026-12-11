.. _ug_inventory_iocage:

.. index:: single: inventory vbotka.freebsd.iocage; Inventory iocage

Inventory vbotka.freebsd.iocage
-------------------------------

This ``iocage`` inventory plugin retrieves inventory hosts from the `iocage(8)`_
jail manager.

.. toctree::
   :maxdepth: 1

   ug_inventory_iocage_basics
   ug_inventory_iocage_dhcp
   ug_inventory_iocage_hooks
   ug_inventory_iocage_properties
   ug_inventory_iocage_tags
   ug_inventory_iocage_aliases

.. hint::

   View the documentation from the command line:

   .. code:: console

      (env) > ansible-doc -t inventory vbotka.freebsd.iocage

.. note::

   This plugin:

   - Requires `sysutils/iocage`_ on the jail host.

   - Extends the `ansible.builtin.constructed`_ inventory plugin (see its
     `Examples`_).

   - Implements inventory caching (see `Enabling inventory cache plugins`_).

.. seealso::

   - `iocage - FreeBSD Jail Manager`_
   - man `iocage(8)`_
   - `Jails and Containers`_
   - Ansible Galaxy: `inventory iocage`_
