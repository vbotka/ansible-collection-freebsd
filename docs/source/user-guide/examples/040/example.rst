.. _example_040:

040 Lookup galaxy_info
----------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: lookup vbotka.freebsd.galaxy_info; Example 040
   single: vbotka.freebsd.galaxy_info; Example 040
   single: galaxy_info; Example 040
   single: galaxy.yml; Example 040
   single: MANIFEST.json; Example 040

Use case
^^^^^^^^

Use the lookup plugin :ref:`vbotka.freebsd.galaxy_info <ug_lookup_galaxy_info>`
to get the collection metadata from ``MANIFEST.json`` or ``galaxy.yml``.

Tree
^^^^

.. code-block:: console

  shell> tree .
  .
  ├── ansible.cfg
  ├── hosts
  └── pb.yml

Synopsis
^^^^^^^^

* In the playbook ``pb.yml``, use the lookup plugin
  :ref:`vbotka.freebsd.galaxy_info <ug_lookup_galaxy_info>` on the control node to:

  * Display the complete collection metadata dictionary.
  * Display the attributes ``authors`` and ``version``.

Requirements
^^^^^^^^^^^^

* :ref:`ug_lookup_galaxy_info`

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

hosts
^^^^^

.. literalinclude:: hosts
   :language: ini

Playbook pb.yml
^^^^^^^^^^^^^^^

.. literalinclude:: pb.yml
   :language: yaml+jinja

Playbook output - collection metadata
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
