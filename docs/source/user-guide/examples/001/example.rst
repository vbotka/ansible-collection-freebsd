.. _example_001:

001 Install iocage
------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: iocage; Example 001
   single: iocage install; Example 001
   single: role vbotka.freebsd.iocage; Example 001
   single: vbotka.freebsd.iocage; Example 001
   single: freebsd_iocage_install; Example 001
   single: freebsd_iocage_debug; Example 001

Use case
^^^^^^^^

Use the `role vbotka.freebsd.iocage`_ to install the `iocage package`_.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── iocage.ini
  └── pb-iocage.yml

Synopsis
^^^^^^^^

* Use the playbook ``pb-iocage.yml`` and the `role vbotka.freebsd.iocage`_ to:

  * Display variables.
  * Install the `iocage package`_ on the managed nodes.

Requirements
^^^^^^^^^^^^

* `Role vbotka.freebsd.iocage`_
* Root privileges on the managed nodes

Notes
^^^^^

* Pass ``-l iocage_0X`` on the command line to limit the play to the managed node
  ``iocage_0X``.

* Remove the ``-l iocage_0X`` limit to run the play on all managed nodes.

* By default, ``iocage`` installation is enabled:
  ``freebsd_iocage_install: true``.

* By default, debug output is disabled:
  ``freebsd_iocage_debug: false``.

.. seealso::

   * `Patterns. Targeting hosts and groups.`_
   * `Variable precedence. Where should I put a variable?`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

.. seealso::

   * `How to build your inventory`_
   * `Connection methods and details`_
   * `Understanding privilege escalation`_
   * `Setting the Python interpreter`_

Playbook pb-iocage.yml
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-iocage.yml
   :language: yaml+jinja

.. seealso::

   * `Ansible playbooks`_

Playbook output - Display variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -l iocage_06 \
                            -t freebsd_iocage_debug -e freebsd_iocage_debug=true \
                            pb-iocage.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

.. note::

   The displayed values of the ``freebsd_iocage_*`` variables are the ``iocage``
   role defaults.

Playbook output - Install iocage
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -l iocage_06 \
                            -t freebsd_iocage_pkg -e freebsd_iocage_debug=true \
                            pb-iocage.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

.. note::

   This debug output shows the result of an already-installed package.
