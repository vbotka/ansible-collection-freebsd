.. _ug_bp_installation:

.. index::
   single: installation; Best practice - installation

Installation
------------

Install and configure `iocage(8)`_ using tasks from `role vbotka.freebsd.iocage`_
to ensure a consistent host setup. Begin by installing the `sysutils/iocage`_
package or port:

.. code:: console

   shell> ansible-playbook -t freebsd_iocage_pkg -e freebsd_iocage_install=true iocage.yml

Activate the target ZFS pool:

.. code:: console

   shell> ansible-playbook -t freebsd_iocage_activate -e freebsd_iocage_activate=true iocage.yml

Configure ``iocage`` defaults:

.. code:: console

   shell> ansible-playbook -t freebsd_iocage_conf iocage.yml

Run sanity checks to validate the installation:

.. code:: console

   shell> ansible-playbook -t freebsd_iocage_sanity iocage.yml

Configure ``/etc/rc.conf`` to manage the ``iocage`` service lifecycle, enabling
automatic startup at boot and clean shutdown:

.. code:: console

   shell> ansible-playbook -t freebsd_iocage_rcconf iocage.yml

.. seealso::

  Example :ref:`example_501`.
