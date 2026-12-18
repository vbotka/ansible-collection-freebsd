.. _ug_concepts_runner:

Runner
------

.. index::
   single: runner; Runner
   single: tasks runner.yml; Runner
   single: role vbotka.freebsd.iocage; Runner
   single: variable freebsd_iocage_runner_cmd; Runner
   single: freebsd_iocage_runner_cmd; Runner
   single: variable freebsd_iocage_runner_exec; Runner
   single: freebsd_iocage_runner_exec; Runner
   single: variable freebsd_iocage_runner_env; Runner
   single: freebsd_iocage_runner_env; Runner
   single: variable freebsd_iocage_runner_fatal; Runner
   single: freebsd_iocage_runner_fatal; Runner
   single: creates; Runner
   single: idempotency; Runner
   single: module vbotka.freebsd.iocage; Runner

.. contents::
   :local:
   :depth: 2

.. _ug_concepts_runner_cmd_dictionary:

freebsd_iocage_runner_cmd dictionary
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The ``freebsd_iocage_runner_cmd`` variable is a dictionary that maps named
command groups to lists of `iocage(8)`_ command items. The ``runner`` tasks in
the `vbotka.freebsd.iocage role`_ execute the command groups selected by
``freebsd_iocage_runner_exec``.

Each item in a command list is a dictionary with the following attributes:

* ``cmd`` (*required*): The `iocage(8)`_ command string to execute.

* ``creates`` (*optional*): A path on the managed host. If the path already
  exists, the command is skipped.

* ``removes`` (*optional*): A path on the managed host. If the path does not
  exist, the command is skipped.

* ``when`` (*optional, default:* ``true``): A boolean expression controlling
  whether the command is executed.

* ``failed_rc`` (*optional, default:* ``1``): The return code
  threshold at or above which the command is considered failed
  (``out.rc >= item.failed_rc | d(1) | int``).

.. important::

   * Every ``cmd`` value in the selected command groups is validated before
     execution. It must begin with ``iocage `` and contain only characters
     matching ``[\w|\s|\.|\-|:|=|/|"]``.

   * Use ``creates`` or ``removes`` when running state-changing commands such as
     ``iocage fetch``, ``iocage create``, or ``iocage clone`` to make repeated
     playbook runs idempotent. See :ref:`ug_concepts_runner_idempotency`.

.. _ug_concepts_runner_execution:

Execution and validation
^^^^^^^^^^^^^^^^^^^^^^^^

The ``freebsd_iocage_runner_exec`` variable is a comma-separated string of keys
from ``freebsd_iocage_runner_cmd`` (for example, ``"fetch,create,clone"``). When
``freebsd_iocage_runner_exec`` is non-empty, the ``runner`` tasks perform the
following steps:

#. Split ``freebsd_iocage_runner_exec`` on ``,`` to build
   ``freebsd_iocage_runner_list``.

#. Assert that all keys in ``freebsd_iocage_runner_list`` exist in
   ``freebsd_iocage_runner_cmd``.

#. Assert that every ``cmd`` in the selected lists matches the allowed
   `iocage(8)`_ command pattern.

#. Execute each item in order using `ansible.builtin.command`_ with
   ``environment: "{{ freebsd_iocage_runner_env }}"``, applying ``when``,
   ``creates``, ``removes``, and ``failed_rc``.

If any task in the block fails, the ``rescue`` section optionally prints debug
information when ``freebsd_iocage_debug`` is enabled and ends execution for the
host via ``ansible.builtin.meta: end_host`` when ``freebsd_iocage_runner_fatal``
is ``true``.

.. _ug_concepts_runner_example:

Example
^^^^^^^

Given the following variables:

.. code-block:: yaml+jinja

   freebsd_iocage_pool: zroot
   freebsd_iocage_pool_mount: /zroot
   freebsd_iocage_mount: "{{ freebsd_iocage_pool_mount }}/iocage"

   fetch:
     - 15.1-RELEASE

   basejails:
     - name: ansible-test
       release: 15.1-RELEASE
       properties:
         ip4_addr: 'vnet0|172.16.99.200/24'

   clones:
     - name: test-611
       clone_from: ansible-test
       properties:
         ip4_addr: 'vnet0|172.16.99.211/24'
     - name: test-612
       clone_from: ansible-test
       properties:
         ip4_addr: 'vnet0|172.16.99.212/24'
     - name: test-613
       clone_from: ansible-test
       properties:
         ip4_addr: 'vnet0|172.16.99.213/24'

   properties:
     vnet: 1
     defaultrouter: 172.16.99.1
     notes: "vmm={{ inventory_hostname }}"

Defining ``freebsd_iocage_runner_exec`` and
``freebsd_iocage_runner_cmd`` using a `Jinja2`_ template with
`from_yaml`_:

.. code-block:: yaml+jinja

   freebsd_iocage_runner_exec: "fetch,create,clone"
   freebsd_iocage_runner_cmd: |
     {% filter from_yaml %}
     fetch:
     {% for release in fetch %}
     - cmd: iocage fetch --release {{ release }}
       creates: {{ freebsd_iocage_mount }}/releases/{{ release }}
     {% endfor %}
     create:
     {% for jail in basejails %}
     - cmd: iocage create --release {{ jail.release }} --name {{ jail.name }}
       creates: {{ freebsd_iocage_mount }}/jails/{{ jail.name }}
     {% endfor %}
     {% for jail in basejails %}
     {% for k, v in ([properties, jail.properties] | combine).items() %}
     - cmd: iocage set {{ k }}={{ v }} {{ jail.name }}
     {% endfor %}
     {% endfor %}
     clone:
     {% for jail in clones %}
     - cmd: iocage clone {{ jail.clone_from }} --name {{ jail.name }}
       creates: {{ freebsd_iocage_mount }}/jails/{{ jail.name }}
     {% endfor %}
     {% for jail in clones %}
     {% for k, v in ([properties, jail.properties] | combine).items() %}
     - cmd: iocage set {{ k }}={{ v }} {{ jail.name }}
     {% endfor %}
     {% endfor %}
     {% endfilter %}

produces:

.. code-block:: yaml

   freebsd_iocage_runner_cmd:
     fetch:
       - cmd: iocage fetch --release 15.1-RELEASE
         creates: /zroot/iocage/releases/15.1-RELEASE
     create:
       - cmd: iocage create --release 15.1-RELEASE --name ansible-test
         creates: /zroot/iocage/jails/ansible-test
       - cmd: iocage set vnet=1 ansible-test
       - cmd: iocage set defaultrouter=172.16.99.1 ansible-test
       - cmd: iocage set notes=vmm=iocage_01 ansible-test
       - cmd: iocage set ip4_addr=vnet0|172.16.99.200/24 ansible-test
     clone:
       - cmd: iocage clone ansible-test --name test-611
         creates: /zroot/iocage/jails/test-611
       - cmd: iocage clone ansible-test --name test-612
         creates: /zroot/iocage/jails/test-612
       - cmd: iocage clone ansible-test --name test-613
         creates: /zroot/iocage/jails/test-613
       - cmd: iocage set vnet=1 test-611
       - cmd: iocage set defaultrouter=172.16.99.1 test-611
       - cmd: iocage set notes=vmm=iocage_01 test-611
       - cmd: iocage set ip4_addr=vnet0|172.16.99.211/24 test-611
       - cmd: iocage set vnet=1 test-612
       - cmd: iocage set defaultrouter=172.16.99.1 test-612
       - cmd: iocage set notes=vmm=iocage_01 test-612
       - cmd: iocage set ip4_addr=vnet0|172.16.99.212/24 test-612
       - cmd: iocage set vnet=1 test-613
       - cmd: iocage set defaultrouter=172.16.99.1 test-613
       - cmd: iocage set notes=vmm=iocage_01 test-613
       - cmd: iocage set ip4_addr=vnet0|172.16.99.213/24 test-613

The commands are executed by importing the ``runner`` tasks from the
`vbotka.freebsd.iocage role`_:

.. code-block:: yaml

   - name: Run commands.
     register: out
     ansible.builtin.import_role:
       name: vbotka.freebsd.iocage
       tasks_from: runner

.. _ug_concepts_runner_idempotency:

Idempotency
^^^^^^^^^^^

Because the ``runner`` tasks delegate execution to `ansible.builtin.command`_,
idempotency is not provided by `iocage(8)`_ itself—it relies on the ``creates``
(and optionally ``removes``) attribute on each command item:

* **iocage fetch** (``creates: /zroot/iocage/releases/15.1-RELEASE``): Once
  the release directory exists, Ansible skips the command and reports ``ok``
  instead of ``changed``, preventing redundant downloads on subsequent runs.

* **iocage create** and **iocage clone** (``creates:
  /zroot/iocage/jails/<name>``): Once the jail directory exists, Ansible skips
  creating or cloning the jail and reports ``ok``. Without ``creates``, running
  ``iocage create`` or ``iocage clone`` against an existing jail would fail.

* **iocage set** (no ``creates`` attribute): These commands run on every
  execution whenever their group is included in ``freebsd_iocage_runner_exec``.
  Because `ansible.builtin.command`_ does not inspect existing jail properties,
  each ``iocage set`` item always reports ``changed``, even if the property
  already has the target value. Omitting ``creates`` here is intentional:
  setting ``creates`` to the jail directory on ``iocage set`` would skip
  property updates whenever the jail already exists.

.. note::

   Idempotency via ``creates`` checks only whether the specified path exists on
   the filesystem; it does not verify the contents or state of that path. For
   example:

   * If an ``iocage fetch`` command fails or is interrupted after creating the
     release directory, subsequent runs will still skip the command.

   * If a jail directory already exists from an earlier configuration (such as a
     different release or clone source), ``iocage create`` and ``iocage clone``
     will still be skipped.

.. _ug_concepts_runner_vs_module:

Comparison with the iocage module
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The ``vbotka.freebsd`` collection also provides the :ref:`iocage
<ug_module_iocage>` module, a declarative Ansible wrapper around the
`iocage(8)`_ CLI. Depending on the use case, ``runner`` offers different
trade-offs compared to the module.

Advantages of ``runner``
""""""""""""""""""""""""

* **Full CLI flexibility**: Any `iocage(8)`_ subcommand and option can be
  invoked directly in ``freebsd_iocage_runner_cmd`` without waiting for module
  support or being limited by module parameter mappings.

* **Single-structure multi-stage orchestration**: Multiple lifecycle stages
  (such as ``fetch``, ``create``, and ``clone``) can be generated in a single
  ``freebsd_iocage_runner_cmd`` dictionary and selectively executed with
  ``freebsd_iocage_runner_exec``.

* **Lower per-item overhead**: Executing a loop of `ansible.builtin.command`_
  calls with filesystem ``creates``/``removes`` checks avoids repeated module
  invocations and `iocage(8)` state queries for each jail or release.

* **Direct transparency and execution control**: Commands map 1-to-1 to the CLI
  invocations run on the host, with explicit control over environment variables
  (``freebsd_iocage_runner_env``), per-item ``when`` conditions, and custom
  return-code thresholds (``failed_rc``).

Disadvantages of ``runner``
"""""""""""""""""""""""""""

* **No state-aware idempotency**: Unlike the :ref:`iocage <ug_module_iocage>`
  module—which queries existing jails and properties and applies only required
  changes—``runner`` relies solely on ``creates``/``removes`` path existence
  checks. As a result, commands without ``creates`` (such as ``iocage set``) run
  unconditionally and always report ``changed``.

* **No automatic side-effect handling**: The :ref:`iocage <ug_module_iocage>`
  module automatically restarts a jail when key properties (``ip4_addr``,
  ``ip6_addr``, ``template``, ``interfaces``, ``vnet``, ``host_hostname``)
  change, and automatically adapts ``clone_from`` depending on whether the
  source is a template or a jail. With ``runner``, restarts and conditional
  steps must be scripted explicitly.

* **No structured Ansible facts**: The :ref:`iocage <ug_module_iocage>` module
  populates ``ansible_facts`` (``iocage_jails`` and ``iocage_plugins``) and
  returns identifiers such as ``uuid`` and ``uuid_short``, whereas ``runner``
  only registers raw ``command`` output in ``out``.

* **Imperative workflow and character constraints**: ``runner`` requires
  writing explicit CLI commands that satisfy the allowed character pattern
  (``[\w|\s|\.|\-|:|=|/|"]``), rather than declarative ``state`` abstractions
  (such as ``present``, ``cloned``, ``started``, or ``absent``).

.. seealso::

   :ref:`example_330`
