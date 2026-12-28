.. _example_301:

301 Module vbotka.freebsd.ucl
-----------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: module vbotka.freebsd.ucl; Example 301
   single: vbotka.freebsd.ucl; Example 301
   single: ucl; Example 301
   single: UCL (Universal Configuration Language); Example 301
   single: uclcmd; Example 301
   single: /etc/pkg/FreeBSD.conf; Example 301
   single: pb-test-01.yml; Example 301
   single: pb-test-02.yml; Example 301

Use case
^^^^^^^^

Test the module :ref:`vbotka.freebsd.ucl <ug_module_ucl>`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── iocage.ini
  ├── pb-test-01.yml
  └── pb-test-02.yml

Synopsis
^^^^^^^^

* On ``iocage_05``:

  * In the playbook ``pb-test-01.yml``:

    * Install `uclcmd`_ using `community.general.pkgng`_ module.
    * Get and display ``FreeBSD.url`` from ``/etc/pkg/FreeBSD.conf``
      using the :ref:`vbotka.freebsd.ucl <ug_module_ucl>` module.

  * In the playbook ``pb-test-02.yml``:

    * Set ``FreeBSD.enabled`` to ``no`` in ``/etc/pkg/FreeBSD.conf``
      (run with ``--check --diff``).

Requirements
^^^^^^^^^^^^

* :ref:`ug_module_ucl`
* `uclcmd`_ on the managed nodes (installed in ``pb-test-01.yml``)
* Root privileges on the managed nodes

Notes
^^^^^

* :ref:`vbotka.freebsd.ucl <ug_module_ucl>` requires `uclcmd`_ on the
  managed node (installed in ``pb-test-01.yml`` with
  ``-t install -e install=true``).
* Privilege escalation (``become: true``) is used to install `uclcmd`_ and
  modify ``/etc/pkg/FreeBSD.conf``, whereas reading ``FreeBSD.url`` with
  ``-t test`` runs without ``become``.
* ``pb-test-02.yml`` is executed with ``--check --diff`` to preview the
  change without modifying ``/etc/pkg/FreeBSD.conf``.

.. seealso::

   * `uclcmd - Command line tool for working with UCL config files`_
   * `UCL (Universal Configuration Language)`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

Playbook pb-test-01.yml
^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test-01.yml
   :language: yaml+jinja

Playbook output - Install uclcmd
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -t install -e install=true pb-test-01.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook output - Get FreeBSD.url
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -t test pb-test-01.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Playbook pb-test-02.yml
^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test-02.yml
   :language: yaml+jinja

Playbook output - Disable FreeBSD repository
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini --check --diff pb-test-02.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:
