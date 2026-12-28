.. _example_043:

043 Filters to_ucl and from_ucl
-------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: filter vbotka.freebsd.to_ucl; Example 043
   single: vbotka.freebsd.to_ucl; Example 043
   single: to_ucl; Example 043
   single: filter vbotka.freebsd.from_ucl; Example 043
   single: vbotka.freebsd.from_ucl; Example 043
   single: from_ucl; Example 043
   single: ucl; Example 043
   single: UCL (Universal Configuration Language); Example 043

Use case
^^^^^^^^

Test the filters :ref:`vbotka.freebsd.to_ucl <ug_filter_to_ucl>` and
:ref:`vbotka.freebsd.from_ucl <ug_filter_from_ucl>`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── pb-test-from-ucl.yml
  ├── pb-test-to-ucl-other.yml
  └── pb-test-to-ucl.yml

Synopsis
^^^^^^^^

* In the playbook ``pb-test-to-ucl.yml``, test the filter
  :ref:`vbotka.freebsd.to_ucl <ug_filter_to_ucl>`.

* In the playbook ``pb-test-from-ucl.yml``, test the filter
  :ref:`vbotka.freebsd.from_ucl <ug_filter_from_ucl>`.

* In the playbook ``pb-test-to-ucl-other.yml``, test other input formats in
  the filter :ref:`vbotka.freebsd.to_ucl <ug_filter_to_ucl>`.

Requirements
^^^^^^^^^^^^

* :ref:`ug_filter_to_ucl`
* :ref:`ug_filter_from_ucl`

Notes
^^^^^

* The filters ``to_ucl`` and ``from_ucl`` require the Python `ucl package`_.

.. seealso::

   * `UCL (Universal Configuration Language)`_
   * :ref:`example_322`

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Playbook pb-test-to-ucl.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test-to-ucl.yml
   :language: yaml+jinja
   :emphasize-lines: 7-14,20

Playbook output - Test to_ucl
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i localhost, pb-test-to-ucl.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:
   :emphasize-lines: 6-13

Playbook pb-test-from-ucl.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test-from-ucl.yml
   :language: yaml+jinja
   :emphasize-lines: 7-16,18-24,32,38

Playbook output - Test from_ucl
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i localhost, pb-test-from-ucl.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:
   :emphasize-lines: 6-13,16-22,27-36,39-42

Playbook pb-test-to-ucl-other.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test-to-ucl-other.yml
   :language: yaml+jinja

Playbook output - Test other input formats in to_ucl
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i localhost, pb-test-to-ucl-other.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:
