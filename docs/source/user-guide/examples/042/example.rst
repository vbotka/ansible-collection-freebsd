.. _example_042:

042 Filters to_ast and ast_to_nginx
-----------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: filter vbotka.freebsd.to_ast; Example 042
   single: vbotka.freebsd.to_ast; Example 042
   single: to_ast; Example 042
   single: filter vbotka.freebsd.ast_to_nginx; Example 042
   single: vbotka.freebsd.ast_to_nginx; Example 042
   single: ast_to_nginx; Example 042
   single: crossplane; Example 042

Use case
^^^^^^^^

Use the :ref:`vbotka.freebsd.to_ast <ug_filter_to_ast>` and
:ref:`vbotka.freebsd.ast_to_nginx <ug_filter_ast_to_nginx>` filters
to create an `NGINX`_ configuration.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── pb-test-ast.yml
  └── pb-test-nginx.yml

Synopsis
^^^^^^^^

* In the playbook ``pb-test-ast.yml``, use the
  :ref:`vbotka.freebsd.to_ast <ug_filter_to_ast>` filter to convert a YAML
  dictionary into a Crossplane-compatible `AST`_ (Abstract Syntax Tree) list
  for generating `NGINX`_ configuration.

* In the playbook ``pb-test-nginx.yml``, use the
  :ref:`vbotka.freebsd.ast_to_nginx <ug_filter_ast_to_nginx>` filter to convert
  a Crossplane AST list into `NGINX`_ configuration text.

Requirements
^^^^^^^^^^^^

* :ref:`ug_filter_to_ast`
* :ref:`ug_filter_ast_to_nginx`

Notes
^^^^^

* The ``ast_to_nginx`` filter requires the Python `package crossplane`_
  on the Ansible controller.

.. seealso::

   * :ref:`example_527`

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Playbook pb-test-ast.yml
^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test-ast.yml
   :language: yaml+jinja
   :emphasize-lines: 7-17

Playbook output - Test to_ast
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i localhost, pb-test-ast.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:
   :emphasize-lines: 6-30

Playbook pb-test-nginx.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test-nginx.yml
   :language: yaml+jinja
   :emphasize-lines: 7-17

Playbook output - Test ast_to_nginx
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i localhost, pb-test-nginx.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:
   :emphasize-lines: 6-19
