.. _example_411:

411 Include variables from nested directories
---------------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: al_include_dir_vars; Example 411
   single: al_include_dir_vars_dir; Example 411
   single: al_vars; Example 411
   single: role vbotka.freebsd.lib; Example 411
   single: vbotka.freebsd.lib; Example 411

Use case
^^^^^^^^

Create a dictionary of variables from nested directories in ``al_vars``. Use the
task file `al_include_dir_vars.yml`_ from the role `vbotka.freebsd.lib`_:

.. code-block:: yaml+jinja

   - name: Create dict of vars from nested directories in al_vars
     vars:
       al_include_dir_vars_dir: "{{ playbook_dir }}/al_vars"
     ansible.builtin.include_role:
       name: vbotka.freebsd.lib
       tasks_from: al_include_dir_vars

Tree
^^^^

::

  shell> tree .
  .
  ├── al_vars
  │   └── team
  │       ├── devel
  │       ├── production
  │       └── qa
  ├── ansible.cfg
  ├── hosts
  └── pb.yml

Synopsis
^^^^^^^^

* On ``localhost``, in the playbook ``pb.yml``, use the task file
  `al_include_dir_vars.yml`_ from `vbotka.freebsd.lib`_ to:

  * Create a dictionary (``al_vars``) of variables' values from nested
    directories in ``al_vars``.
  * Display the created dictionary.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.lib`_

Notes
^^^^^

* ``al_include_dir_vars`` builds the nested dictionary ``al_vars`` mirroring
  the directory hierarchy under ``al_include_dir_vars_dir``
  (``al_vars/team/{devel,production,qa}`` maps to
  ``al_vars.team.{devel,production,qa}``).
* The files under ``al_vars/team/`` do not require a ``.yml`` extension and
  contain YAML lists rather than ``key: value`` variable declarations; each
  file's contents become the value of the corresponding key.

.. note::

   | `vbotka.freebsd.lib`_ is the role **lib** in the `collection vbotka.freebsd`_.
   | `vbotka.ansible_lib`_ is the role **ansible_lib** in the namespace `vbotka`_.

.. seealso::

   * `al_include_dir_vars.yml`_
   * `Special variable playbook_dir`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

hosts
^^^^^

.. literalinclude:: hosts
   :language: ini

al_vars
^^^^^^^

.. literalinclude:: al_vars/team/devel
   :language: yaml+jinja
   :caption:

.. literalinclude:: al_vars/team/production
   :language: yaml+jinja
   :caption:

.. literalinclude:: al_vars/team/qa
   :language: yaml+jinja
   :caption:

Expected results
^^^^^^^^^^^^^^^^

.. code-block:: yaml+jinja

   al_vars:
     team:
       devel:
         - team: devel
           users: [charlie, david]
       production:
         - team: production
           users: [alice, bob]
       qa:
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
   :emphasize-lines: 26-38
   :force:
