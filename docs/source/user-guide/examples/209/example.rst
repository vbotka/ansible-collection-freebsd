.. _example_209:

209 Create iocage pkglist file
------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: pkglist; Example 209
   single: pkgs.json; Example 209
   single: freebsd_iocage_pkglist; Example 209
   single: role vbotka.freebsd.iocage; Example 209
   single: vbotka.freebsd.iocage; Example 209
   single: template ansible-apache; Example 209
   single: ansible-apache; Example 209
   single: pb-pkglist.yml; Example 209
   single: pb_iocage_template.yml; Example 209
   single: Apache HTTP Server; Example 209

Use case
^^^^^^^^

Use the `role vbotka.freebsd.iocage`_ to create an `iocage(8)`_ package
list for `automatic package installation`_. Create an `iocage template`_
for `Apache HTTP Server`_.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── files
  │   ├── pk_admins.txt
  │   └── pkgs.json
  ├── group_vars
  │   └── all
  │       ├── pkgdict_versions.yml
  │       ├── pkgdict.yml
  │       └── pkglist.yml
  ├── host_vars
  │   ├── iocage_05
  │   │   └── iocage.yml
  │   └── iocage_06
  │       └── iocage.yml
  ├── iocage.ini
  └── pb-pkglist.yml

Synopsis
^^^^^^^^

* On the control node, in the playbook ``pb-pkglist.yml``, use the
  `role vbotka.freebsd.iocage`_ to create the `iocage(8)`_ package list
  ``files/pkgs.json`` for `automatic package installation`_ of the
  `Apache HTTP Server`_.

* On the managed nodes, in the playbook :ref:`ug_pb-iocage-template`, create
  the `iocage template`_ ``ansible-apache``.

Requirements
^^^^^^^^^^^^

* `Role vbotka.freebsd.iocage`_
* Playbook :ref:`ug_pb-iocage-template`
* An activated ``iocage`` installation
* Fetched releases
* Root privileges on the managed nodes

Notes
^^^^^

* Use the same ``pkgdict_*.yml`` variables in:

  * `Role vbotka.freebsd.poudriere`_ to build packages.
  * `Role vbotka.freebsd.packages`_ to install packages.
  * `Role vbotka.freebsd.iocage`_ to install packages in jails.

* The inventory ``iocage.ini`` is not needed to create the file
  ``pkgs.json``. It would be sufficient to run the play on ``localhost``. It is
  used here because normally the ``pkgs.json`` files, after being created, are
  used on the ``iocage`` managed nodes.

* This example covers the simplest case of creating a common ``pkgs.json`` file
  for all managed nodes in the group ``iocage``.

* See the tasks in ``playbooks/pb_iocage_template/pkglist.yml`` to see how the
  ``template`` attribute ``pkglist`` is used.

.. seealso::

   * man `iocage(8)`_

   * ``pkgdict_*.yml`` variables in the `role vbotka.freebsd.postinstall
     defaults`_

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

.. literalinclude:: group_vars/all/pkglist.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/pkgdict.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/pkgdict_versions.yml
   :language: yaml+jinja
   :caption:

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/iocage_05/iocage.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/iocage.yml
   :language: yaml+jinja
   :caption:

Playbook pb-pkglist.yml
^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-pkglist.yml
   :language: yaml+jinja

Playbook output - Create pkgs.json
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-pkglist.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Result
^^^^^^

.. literalinclude:: files/pkgs.json
   :language: json
   :caption:

Playbook output - Create template
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini vbotka.freebsd.pb_iocage_template.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Templates
^^^^^^^^^

.. literalinclude:: out/out-03.txt
   :language: console
   :caption: [iocage_05]# iocage list -lt

.. literalinclude:: out/out-04.txt
   :language: console
   :caption: [iocage_06]# iocage list -lt
