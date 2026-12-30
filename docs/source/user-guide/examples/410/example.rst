.. _example_410:

410 Include variables from conf.d
---------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: al_include_confd_vars_list; Example 410
   single: al_include_confd_vars_list_type; Example 410
   single: al_include_confd_dir; Example 410
   single: conf.d; Example 410
   single: role vbotka.freebsd.lib; Example 410
   single: vbotka.freebsd.lib; Example 410

Use case
^^^^^^^^

Create a list of variables from files in the ``conf.d`` directory. Use the task
file `al_include_confd_vars_list.yml`_ from the role `vbotka.freebsd.lib`_:

.. code-block:: yaml+jinja

   - name: Create list of vars from files in directory conf.d
     vars:
       al_include_confd_dir: "{{ playbook_dir }}/conf.d"
     ansible.builtin.import_role:
       name: vbotka.freebsd.lib
       tasks_from: al_include_confd_vars_list

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── conf.d
  │   ├── devel.yml
  │   ├── production.yml
  │   └── qa.yml
  ├── hosts
  └── pb.yml

Synopsis
^^^^^^^^

* On ``localhost``, in the playbook ``pb.yml``, use the task file
  `al_include_confd_vars_list.yml`_ from `vbotka.freebsd.lib`_ to:

  * Collect variables' values from files in ``conf.d`` into
    ``al_include_confd_vars_list`` using both ``plain`` (default) and
    ``fname`` list types.
  * Display the resulting lists.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.lib`_

Notes
^^^^^

* Variable names are not collected. The resulting list contains only the
  variables' values.
* Files in ``conf.d`` are processed in alphabetical order (``devel.yml``,
  ``production.yml``, ``qa.yml``).

.. note::

   | `vbotka.freebsd.lib`_ is the role **lib** in the `collection vbotka.freebsd`_.
   | `vbotka.ansible_lib`_ is the role **ansible_lib** in the namespace `vbotka`_.

.. seealso::

   * `al_include_confd_vars_list.yml`_
   * `Special variable playbook_dir`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

hosts
^^^^^

.. literalinclude:: hosts
   :language: ini

conf.d
^^^^^^

.. literalinclude:: conf.d/devel.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: conf.d/production.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: conf.d/qa.yml
   :language: yaml+jinja
   :caption:

Expected results
^^^^^^^^^^^^^^^^

.. code-block:: yaml+jinja

   al_include_confd_vars_list_type: plain
   al_include_confd_vars_list:
     - team: devel
       users: [charlie, david]
     - team: production
       users: [alice, bob]
     - team: qa1
       users: [mallory, ted]
     - team: qa2
       users: [darth, wendy]

.. code-block:: yaml+jinja

   al_include_confd_vars_list_type: fname
   al_include_confd_vars_list:
     - fname: devel
       vars:
         - team: devel
           users: [charlie, david]
     - fname: production
       vars:
         - team: production
           users: [alice, bob]
     - fname: qa
       vars:
         - team: qa1
           users: [mallory, ted]
         - team: qa2
           users: [darth, wendy]

Playbook pb.yml
^^^^^^^^^^^^^^^

.. literalinclude:: pb.yml
   :language: yaml+jinja

Playbook output - Display variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook pb.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :emphasize-lines: 44-53, 105-120
   :force: