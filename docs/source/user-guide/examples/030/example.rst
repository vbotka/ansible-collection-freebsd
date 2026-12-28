.. _example_030:

030 Custom facts
----------------

This example extends :ref:`example_020`.

.. contents::
   :local:
   :depth: 1

.. index::
   single: custom facts; Example 030
   single: ansible_local; Example 030
   single: freebsd_iocage_facts; Example 030
   single: iocage.fact; Example 030
   single: filter vbotka.freebsd.iocage; Example 030
   single: role vbotka.freebsd.iocage; Example 030
   single: vbotka.freebsd.iocage; Example 030

Use case
^^^^^^^^

Create `custom facts`_ to provide a dictionary of `iocage(8)`_ lists
(``jails``, ``plugins``, ``releases``, ``templates``). Use the filter
:ref:`vbotka.freebsd.iocage <ug_filter_iocage>` to parse the dictionary.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── iocage.ini
  ├── pb-iocage.yml
  └── pb-test.yml

Synopsis
^^^^^^^^

* On the managed nodes, in the playbook ``pb-iocage.yml``, use the
  `role vbotka.freebsd.iocage`_ to:

  * Create the custom fact script ``/etc/ansible/facts.d/iocage.fact``.

* In the playbook ``pb-test.yml``:

  * Collect the `custom facts`_ (``ansible_local``) from the managed nodes.
  * Parse ``ansible_local.iocage`` using the filter
    :ref:`vbotka.freebsd.iocage <ug_filter_iocage>`.

* TODO:

  * Create the inventory group ``test`` and `compose`_ variables.
  * Display the hosts and composed variables in the group ``test``.
  * Display all groups.

Requirements
^^^^^^^^^^^^

* `Role vbotka.freebsd.iocage`_
* :ref:`ug_filter_iocage`
* Jails created in previous examples
* Root privileges on the managed nodes

Notes
^^^^^

* The tag ``freebsd_iocage_facts`` with ``freebsd_iocage_facts=true`` deploys
  ``/etc/ansible/facts.d/iocage.fact`` on the managed nodes.
* The script ``/etc/ansible/facts.d/iocage.fact`` outputs JSON containing the
  raw ``iocage list`` output for ``jails``, ``plugins``, ``releases``, and
  ``templates``.

.. seealso::

   * `Adding custom facts`_
   * :ref:`ug_bp_usecases_dynamic_inventory_methods`

Jails
^^^^^

.. literalinclude:: out/out-01.txt
   :language: console
   :caption: [iocage_05]# iocage list -l

.. literalinclude:: out/out-02.txt
   :language: console
   :caption: [iocage_06]# iocage list -l

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

Playbook pb-iocage.yml
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-iocage.yml
   :language: yaml+jinja

Playbook output - Display versions
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t freebsd_iocage_debug -e freebsd_iocage_debug=true \
                            pb-iocage.yml \
          | grep version

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:

Playbook output - Create scripts
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t freebsd_iocage_facts -e freebsd_iocage_facts=true \
                            pb-iocage.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Display custom fact script
^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   [iocage_05]# cat /etc/ansible/facts.d/iocage.fact

.. literalinclude:: out/out-05.txt
   :language: python

.. important::

   The script needs ``python3``. Install ``lang/python3``:

   "This is a meta port to the Python 3.x interpreter and provides symbolic
   links to bin/python3, bin/pydoc3, bin/idle3 and so on to allow compatibility
   with minor version agnostic python scripts."

   -- FreeBSD Ports Description (lang/python3)

.. hint::

   See other scripts for Ansible `custom facts`_ provided by the `role
   vbotka.freebsd.iocage`_ in the directory ``files``.

Playbook pb-test.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test.yml
   :language: yaml+jinja

Playbook output - Display custom facts
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -l iocage_05 pb-test.yml

.. literalinclude:: out/out-06.txt
   :language: yaml+jinja
   :force:
