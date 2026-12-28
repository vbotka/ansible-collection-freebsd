.. _example_041:

041 Filter project
------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: filter vbotka.freebsd.project; Example 041
   single: vbotka.freebsd.project; Example 041
   single: project; Example 041

Use case
^^^^^^^^

Use the filter :ref:`vbotka.freebsd.project <ug_filter_project>` to restructure
a ``project`` dictionary.

See the concept :ref:`ug_concepts_project`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  └── pb.yml

Synopsis
^^^^^^^^

* In the playbook ``pb.yml``, use the filter
  :ref:`vbotka.freebsd.project <ug_filter_project>` on the control node to
  restructure a dictionary of jails defined with ``vmm`` (host) and
  ``class`` attributes:

  * Group full jail specifications under their respective hosts (``vmm``).

  * Invert the ``class`` attribute into a reverse-lookup dictionary mapping
    class names to lists of jail names.

Requirements
^^^^^^^^^^^^

* :ref:`ug_filter_project`

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Playbook pb.yml
^^^^^^^^^^^^^^^

.. literalinclude:: pb.yml
   :language: yaml+jinja
   :emphasize-lines: 7-22,24-25

Playbook output - Test filter project
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i localhost, pb.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:
   :emphasize-lines: 6-24,29-33
