.. _example_045:

045 Filter combine_properties
-----------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: filter vbotka.freebsd.combine_properties; Example 045
   single: vbotka.freebsd.combine_properties; Example 045
   single: combine_properties; Example 045
   single: project; Example 045
   single: swarms; Example 045
   single: property notes; Example 045
   single: notes; Example 045

Use case
^^^^^^^^

Test the filter :ref:`vbotka.freebsd.combine_properties
<ug_filter_combine_properties>`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── iocage.ini
  ├── pb-project.yml
  └── pb.yml

Synopsis
^^^^^^^^

* In the playbook ``pb.yml``, use the filter
  :ref:`vbotka.freebsd.combine_properties <ug_filter_combine_properties>` to
  combine `iocage properties`_ for dictionaries of:

  * Jails: Use the default ``notes`` (``['vmm', 'class']``).

  * Swarms: Set ``notes=['vmm', 'class', 'swarm']``.

* In the playbook ``pb-project.yml``, use the filter
  :ref:`vbotka.freebsd.combine_properties <ug_filter_combine_properties>` to
  combine `iocage properties`_ for the dictionary
  :ref:`project <ug_concepts_project>`.

Requirements
^^^^^^^^^^^^

* :ref:`ug_filter_combine_properties`

Notes
^^^^^

* Filter plugins execute on the Ansible control node; the playbooks target
  ``iocage_06`` so ``inventory_hostname`` resolves to that host.

.. seealso::

   * :ref:`ug_filter_combine_properties`
   * :ref:`ug_concepts_project`

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

Playbook pb.yml
^^^^^^^^^^^^^^^

.. literalinclude:: pb.yml
   :language: yaml+jinja

Playbook output - Test jails and swarms
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -l iocage_06 pb.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook pb-project.yml
^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-project.yml
   :language: yaml+jinja

Playbook output - Test project
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -l iocage_06 pb-project.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:
