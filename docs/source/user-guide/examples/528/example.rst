.. _example_528:

528 Log server and clients (ansible-conf-roles)
-----------------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: ansible_init; Example 528
   single: service ansible_init; Example 528
   single: template ansible-init; Example 528
   single: firstboot; Example 528
   single: ansible-conf-init; Example 528
   single: ansible-conf-roles; Example 528
   single: repo ansible-conf-init; Example 528
   single: repo ansible-conf-roles; Example 528
   single: ansible-pull; Example 528
   single: pb_iocage_project_create_from_templates.yml; Example 528
   single: filter vbotka.freebsd.project; Example 528
   single: vbotka.freebsd.project; Example 528
   single: project; Example 528
   single: connection vbotka.freebsd.jailexec; Example 528
   single: vbotka.freebsd.jailexec; Example 528
   single: jailexec; Example 528
   single: inventory vbotka.freebsd.iocage2; Example 528
   single: ai_db_class; Example 528
   single: ai_conf_roles; Example 528
   single: syslog-ng; Example 528
   single: loggen; Example 528
   single: log server; Example 528
   single: log client; Example 528
   single: pkg repo; Example 528
   single: pkg_repos_conf; Example 528

Use case
^^^^^^^^

Use the `iocage template`_ ``ansible-init`` created in :ref:`example_529` or
:ref:`example_524`. Configure the repository `ansible-conf-init`_ to pull the
jails' configuration from the repository `ansible-conf-roles`_. Create jails
from the template. Put the configuration files for the classes ``log-server``
and ``log-client`` into the jails' directories ``/root/ansible-vars``. Run
`ansible-pull`_ asynchronously.

See the concept :ref:`ug_concepts_ansible_conf_roles`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── files
  │   ├── ai-conf-roles.yml
  │   ├── ai-db-class.yml
  │   ├── log-client
  │   │   ├── syslog-ng-client-pkg.yml
  │   │   └── syslog-ng-client.yml
  │   ├── log-server
  │   │   ├── syslog-ng-server-pkg.yml
  │   │   └── syslog-ng-server.yml
  │   └── pkg-repo.yml
  ├── group_vars
  │   └── iocage
  │       ├── project-hosts.yml
  │       └── project.yml
  ├── hosts
  │   ├── 05_iocage2.yml
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── iocage.ini
  ├── pb-logclient-test.yml
  ├── pb-logserver-test.yml
  └── templates
      └── project-hosts.yml.j2

Synopsis
^^^^^^^^

* On the managed nodes, in the playbook
  :ref:`ug_pb-iocage-project-create-from-templates`:

  * Create and start ``log-server-01`` and ``www-01`` on ``iocage_05``, and
    ``log-server-02`` and ``www-02`` on ``iocage_06``, from the template
    ``ansible-init``.

  * Copy the files from ``files/`` (including ``pkg-repo.yml``) and
    ``templates/project-hosts.yml.j2`` into ``/root/ansible-vars`` inside the
    jails.

* In the inventory plugins :ref:`vbotka.freebsd.iocage2
  <ug_inventory_iocage2>` and `ansible.builtin.constructed`_, create the
  inventory groups ``log_servers`` (``log_server_01``, ``log_server_02``),
  ``log_clients`` (``www_01``, ``www_02``), ``state_*``, and ``vmm_*``.

* On first boot, wait for `ansible-pull`_ to configure the jails
  asynchronously via `ansible-conf-init`_ and `ansible-conf-roles`_
  (installing packages from ``pkg-repo``).

* Targeting ``log_servers`` and ``log_clients``:

  * In ``pb-logserver-test.yml``, test ``syslog-ng`` and ``loggen`` on
    ``log_servers``.

  * In ``pb-logclient-test.yml``, send test messages from ``log_clients``
    with ``loggen`` and display the collected logs on ``log_servers``.

Requirements
^^^^^^^^^^^^

* Playbook :ref:`ug_pb-iocage-project-create-from-templates`
* :ref:`ug_filter_project`
* :ref:`ug_inventory_iocage2`
* :ref:`ug_connection_jailexec`
* Jail ``repos`` created in :ref:`example_523`
* Jail ``pkg-repo`` created in :ref:`example_527`
* Template ``ansible-init`` created in:

  * :ref:`example_529`, or
  * :ref:`example_524`

* Root privileges on the managed nodes

Notes
^^^^^

* See `Practical rc.d scripting in BSD`_.
* See the option ``firstboot_sentinel`` in man `rc.conf(5)`_.

.. seealso::

   * The ``Troubleshooting`` section in :ref:`example_526`
   * GitHub repositories:

     * `ansible-conf-init`_
     * `ansible-conf-roles`_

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

.. literalinclude:: hosts/05_iocage2.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: hosts/06_iocage2.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: hosts/99_constructed.yml
   :language: yaml+jinja
   :caption:

group_vars
^^^^^^^^^^

.. literalinclude:: group_vars/iocage/project-hosts.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/iocage/project.yml
   :language: yaml+jinja
   :caption:

templates
^^^^^^^^^

.. literalinclude:: templates/project-hosts.yml.j2
   :language: jinja
   :caption:

files
^^^^^

.. literalinclude:: files/ai-db-class.yml
   :language: yaml+jinja
   :caption:

.. note::

   The playbook ``pb-init.yml`` (from the `ansible-conf-init`_ repository) reads
   this file from ``/root/ansible-vars`` using the
   `ansible.builtin.include_vars`_ module (precedence 18). The ``ai_db_class``
   dictionary overrides the values defined in the repository's
   ``host_vars``. See `Understanding variable precedence`_.

.. literalinclude:: files/ai-conf-roles.yml
   :language: yaml+jinja
   :caption:

.. note::

   The playbook ``pb-roles.yml`` (from the `ansible-conf-roles`_ repository)
   reads this file from ``/root/ansible-vars``. The repository does not provide
   a default ``ai_conf_roles`` dictionary.

.. literalinclude:: files/pkg-repo.yml
   :language: yaml+jinja
   :caption:

.. note::

   To install packages, the jails use ``pkg-repo`` created in :ref:`example_527`.

.. warning::

   This configuration is minimal and functional for an isolated lab or trusted
   internal LAN, but it poses several security risks in production or shared
   network environments.

.. literalinclude:: files/log-client/syslog-ng-client-pkg.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: files/log-client/syslog-ng-client.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: files/log-server/syslog-ng-server-pkg.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: files/log-server/syslog-ng-server.yml
   :language: yaml+jinja
   :caption:

Playbook output - Create jails
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts -i iocage.ini \
                            vbotka.freebsd.pb_iocage_project_create_from_templates.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Graph
^^^^^

.. code-block:: console

   (env) > ansible-inventory -i hosts --graph

.. literalinclude:: out/out-02.txt
   :language: console

Jails
^^^^^

.. literalinclude:: out/out-03.txt
   :language: console
   :caption: [iocage_05]# iocage list -l

.. literalinclude:: out/out-04.txt
   :language: console
   :caption: [iocage_06]# iocage list -l

Playbook pb-logserver-test.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-logserver-test.yml
   :language: yaml+jinja

Playbook output - Test Log Server
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-logserver-test.yml

.. literalinclude:: out/out-06.txt
   :language: yaml+jinja
   :force:

Playbook pb-logclient-test.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-logclient-test.yml
   :language: yaml+jinja

Playbook output - Test Log Clients
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-logclient-test.yml

.. literalinclude:: out/out-07.txt
   :language: yaml+jinja
   :force:

.. hint::

   Use the `lnav(1)`_ utility on the log server to display all log files
   in the ``/var/log/remote`` directory. Run the following commands on
   the iocage host::

     shell> iocage console log-server-01
     root@log-server-01:~ # lnav -r /var/log/remote/

   In the log files, see the ``ansible-pull`` command, e.g.::

     ansible-pull -i hosts -U git://172.16.95.21/ansible-conf-roles \
                  -d /root/ansible-conf-roles \
                  -e "ai_vars=/root/ansible-vars" \
                  -e "ai_pull_mode=true" pb-roles.yml \
     && echo '[INFO] ansible-pull finished.'
