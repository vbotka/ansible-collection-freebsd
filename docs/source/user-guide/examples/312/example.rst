.. _example_312:

312 Create haproxy user, group, and login class
-----------------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: postinstall; Example 312
   single: vbotka.freebsd.postinstall; Example 312
   single: role vbotka.freebsd.postinstall; Example 312
   single: module vbotka.freebsd.cgetent; Example 312
   single: vbotka.freebsd.cgetent; Example 312
   single: cgetent; Example 312
   single: haproxy; Example 312
   single: /etc/login.conf; Example 312
   single: fp_groups_conf; Example 312
   single: fp_users_conf; Example 312
   single: fp_login_conf; Example 312
   single: fp_login_conf_update; Example 312
   single: ansible_facts.cgetent; Example 312
   single: pb.yml; Example 312

Use case
^^^^^^^^

Create ``haproxy`` user and group. Add ``haproxy`` class into the file
``/etc/login.conf``. Use the role `vbotka.freebsd.postinstall`_ and module
:ref:`vbotka.freebsd.cgetent <ug_module_cgetent>`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── group_vars
  │   └── iocage
  │       └── haproxy.yml
  ├── iocage.ini
  └── pb.yml

Synopsis
^^^^^^^^

* On the managed nodes, in the playbook ``pb.yml``:

  * Import ``groups`` and ``users`` from the role
    `vbotka.freebsd.postinstall`_ to add the ``haproxy`` group and user.
  * Use :ref:`vbotka.freebsd.cgetent <ug_module_cgetent>` to read
    ``/etc/login.conf`` into ``ansible_facts.cgetent``.
  * Combine ``ansible_facts.cgetent`` with ``fp_login_conf_update`` to create
    ``fp_login_conf``.
  * Import ``login`` from the role `vbotka.freebsd.postinstall`_ to update
    ``/etc/login.conf`` with the ``haproxy`` login class.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.postinstall`_
* :ref:`ug_module_cgetent`
* Root privileges on the managed nodes

Notes
^^^^^

* Importing ``tasks_from: groups``, ``tasks_from: users``, and
  ``tasks_from: login`` runs only those task groups from
  `vbotka.freebsd.postinstall`_ without executing the rest of the role.
* Reading ``/etc/login.conf`` into ``ansible_facts.cgetent`` and combining it
  with ``fp_login_conf_update`` preserves all existing login classes when
  ``login.conf-v2.j2`` regenerates ``/etc/login.conf``.
* Pass ``-e debug=true`` to display the merged ``fp_login_conf`` dictionary.

.. note::

   | `vbotka.freebsd.postinstall`_ is the role **postinstall** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_postinstall`_ is the role **freebsd_postinstall** in the namespace `vbotka`_.

.. seealso::

   * `Ansible role FreeBSD postinstall`_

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

.. literalinclude:: group_vars/iocage/haproxy.yml
   :language: yaml+jinja
   :caption:

Playbook pb.yml
^^^^^^^^^^^^^^^

.. literalinclude:: pb.yml
   :language: yaml+jinja

Playbook output - Create haproxy user, group, and login class
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:
