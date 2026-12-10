.. _ug_inventory_iocage:

.. index:: single: inventory vbotka.freebsd.iocage; Inventory iocage

Inventory vbotka.freebsd.iocage
-------------------------------

This ``iocage`` inventory plugin gets the inventory from the `iocage(8)`_ jail
manager.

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

   - Extends `inventory plugin ansible.builtin.constructed`_. See the
     `Examples`_.

   - Implements inventory caching. See `Enabling inventory cache
     plugins`_.

.. seealso::

   - `iocage - FreeBSD Jail Manager`_
   - `man iocage(8)`_
   - `Jails and Containers`_
   - Ansible Galaxy `inventory iocage`_
