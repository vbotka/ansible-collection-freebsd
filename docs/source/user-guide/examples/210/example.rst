.. _example_210:

210 Test empty iocage notes
---------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: iocage notes; Example 210
   single: property notes; Example 210
   single: notes; Example 210
   single: inventory vbotka.freebsd.iocage; Example 210
   single: option get_properties; Example 210
   single: get_properties; Example 210
   single: option compose; Example 210
   single: compose; Example 210
   single: variable iocage_properties; Example 210
   single: iocage_properties; Example 210
   single: variable iocage_tags; Example 210
   single: iocage_tags; Example 210
   single: pb-iocage.yml; Example 210
   single: pb-test.yml; Example 210

Use case
^^^^^^^^

Test empty `iocage notes`_. Create ``iocage_tags``. The result should be an empty
dictionary.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── hosts
  │   └── 06_iocage.yml
  ├── iocage.ini
  ├── pb-iocage.yml
  └── pb-test.yml

Synopsis
^^^^^^^^

* On the managed node ``iocage_06``, in the playbook ``pb-iocage.yml``:

  * Run ``iocage get notes test-611`` and display the result and its type.

* In the inventory plugin :ref:`vbotka.freebsd.iocage <ug_inventory_iocage>`
  and the playbook ``pb-test.yml``:

  * Compose ``iocage_tags`` from ``iocage_properties.notes``.
  * Display ``iocage_properties.notes``, its type, and ``iocage_tags`` for
    ``test-611``.

Requirements
^^^^^^^^^^^^

* :ref:`ug_inventory_iocage`

Notes
^^^^^

* When the ``notes`` property is unset, ``iocage get notes`` (and
  ``iocage_properties.notes``) returns the string ``'none'``.
* Because ``'none'`` contains no ``key=value`` pairs,
  ``regex_findall('(\\w+)=([\\w\\-,]+)')`` returns an empty list and
  ``dict(...)`` produces ``{}`` for ``iocage_tags``.

.. seealso::

   * `Set Jail Property`_
   * `Binary iocage`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

hosts
^^^^^

.. literalinclude:: hosts/06_iocage.yml
   :language: yaml+jinja
   :caption:

Jails
^^^^^

.. literalinclude:: out/out-01.txt
   :language: console
   :caption: [iocage_06]# iocage list -l

Playbook pb-iocage.yml
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-iocage.yml
   :language: yaml+jinja

Playbook output - Empty notes
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-iocage.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Playbook pb-test.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test.yml
   :language: yaml+jinja

Playbook output - Empty iocage_tags
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-test.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:
   :emphasize-lines: 6-7,11
