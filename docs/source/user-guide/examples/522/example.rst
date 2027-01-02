.. _example_522:

522 iocage templates ansible-syslogng-*
---------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: template ansible-syslogng-server; Example 522
   single: template ansible-syslogng-client; Example 522
   single: role vbotka.freebsd.iocage_template; Example 522
   single: vbotka.freebsd.iocage_template; Example 522
   single: role vbotka.freebsd.postinstall; Example 522
   single: vbotka.freebsd.postinstall; Example 522
   single: connection vbotka.freebsd.jailexec; Example 522
   single: inventory vbotka.freebsd.iocage2; Example 522
   single: syslog-ng; Example 522
   single: syslogd; Example 522
   single: loggen; Example 522
   single: log server; Example 522
   single: log client; Example 522
   single: DHCP; Example 522

Use case
^^^^^^^^

Configure and run a log server. Configure log clients and test them. Use
`syslog-ng`_. Create templates ``ansible-syslogng-server`` and
``ansible-syslogng-client``. Create jails from the templates.

Quoting `syslog-ng - FreeBSD Wiki`_:

    "One of the most typical use of syslog-ng is central log aggregation. ... It
    collects log messages on TCP port 514 and saves them to directories and
    files based on sender host name and current date."

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── files
  │   ├── pkgs-logclient.json
  │   └── pkgs-logserver.json
  ├── group_vars
  │   └── all
  │       └── project-hosts.yml
  ├── hosts
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── host_vars
  │   ├── ansible_syslogng_client
  │   │   └── syslog-ng-client.yml
  │   ├── ansible_syslogng_server
  │   │   └── syslog-ng-server.yml
  │   └── iocage_06
  │       ├── local-pkg-conf.yml
  │       └── template.yml
  ├── iocage.ini
  ├── pb-create-jails.yml
  ├── pb-iocage-template-stop-convert.yml
  ├── pb-iocage-template.yml
  ├── pb-logclient-test.yml
  ├── pb-logclient.yml
  ├── pb-logserver-test.yml
  ├── pb-logserver.yml
  └── templates
      └── local.conf.j2

Synopsis
^^^^^^^^

* On ``iocage_06``:

  * In ``pb-iocage-template.yml``, use `vbotka.freebsd.iocage_template`_ to
    create and start the jails ``ansible-syslogng-server`` and
    ``ansible-syslogng-client``.

  * In ``pb-iocage-template-stop-convert.yml``, stop and convert them into the
    templates ``ansible-syslogng-server`` and ``ansible-syslogng-client``.

  * In ``pb-create-jails.yml``, clone and start ``log-server``, ``foo``, and
    ``bar`` from those templates.

* On the pre-template jails ``ansible_syslogng_server`` and
  ``ansible_syslogng_client``:

  * In ``pb-logserver.yml`` and ``pb-logclient.yml``, use
    `vbotka.freebsd.postinstall`_ to configure `syslog-ng server`_ and
    `syslog-ng client`_ (and disable ``syslogd``).

* On the cloned jails in ``log_servers`` and ``log_clients``:

  * In ``pb-logserver-test.yml`` and ``pb-logclient-test.yml``, verify
    centralized logging with ``loggen`` and inspect ``/var/log/remote``.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.iocage_template`_
* Role `vbotka.freebsd.postinstall`_
* :ref:`ug_inventory_iocage2`
* :ref:`ug_connection_jailexec`
* Package repository created in :ref:`example_322`
* Activated `iocage(8)`_ installation
* Fetched releases
* Root privileges on the managed nodes

Notes
^^^^^

* This example creates the same functionality as :ref:`example_521`. Here,
  iocage templates are used instead of iocage plugins.

* The same functionality is also created in :ref:`example_526`.

* In this example, DHCP is provided by the iocage host. See :ref:`example_440`.

.. note::

   | `vbotka.freebsd.iocage_template`_ is the role **iocage_template** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_iocage_template`_ is the role **freebsd_iocage_template** in the namespace `vbotka`_.
   | `vbotka.freebsd.postinstall`_ is the role **postinstall** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_postinstall`_ is the role **freebsd_postinstall** in the namespace `vbotka`_.

.. seealso::

   * `syslog-ng - FreeBSD Wiki`_
   * `syslog-ng - documentation`_
   * `Configuring System Logging - FreeBSD Handbook`_
   * Documentation `Ansible role FreeBSD postinstall`_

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

.. literalinclude:: hosts/06_iocage2.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: hosts/99_constructed.yml
   :language: yaml+jinja
   :caption:

group_vars
^^^^^^^^^^

.. literalinclude:: group_vars/all/project-hosts.yml
   :language: yaml+jinja
   :caption:

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/ansible_syslogng_client/syslog-ng-client.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/ansible_syslogng_server/syslog-ng-server.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/template.yml
   :language: yaml+jinja
   :caption:

.. note::

   ``files/*`` are disabled in the ``fit_templates`` dictionary. The attribute
   ``pkg`` is used instead. The installation from the local package repository
   is faster.

.. literalinclude:: host_vars/iocage_06/local-pkg-conf.yml
   :language: yaml+jinja
   :caption:

files
^^^^^

.. literalinclude:: files/pkgs-logclient.json
   :language: json
   :caption:

.. literalinclude:: files/pkgs-logserver.json
   :language: json
   :caption:

templates
^^^^^^^^^

.. literalinclude:: templates/local.conf.j2
   :language: jinja
   :caption:

Playbook pb-iocage-template.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-iocage-template.yml
   :language: yaml+jinja

Playbook output - Create templates
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-iocage-template.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook pb-logserver.yml
^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-logserver.yml
   :language: yaml+jinja

Playbook output - Configure Log Server
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-logserver.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Playbook pb-logclient.yml
^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-logclient.yml
   :language: yaml+jinja

Playbook output - Configure Log Client
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-logclient.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:

Playbook pb-iocage-template-stop-convert.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-iocage-template-stop-convert.yml
   :language: yaml+jinja

Playbook output - Convert ansible-syslogng-* to templates
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-iocage-template-stop-convert.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Templates
^^^^^^^^^

.. code-block:: console

   shell> ssh admin@iocage_06 sudo iocage list -lt

.. literalinclude:: out/out-05.txt
   :language: console

Playbook pb-create-jails.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-create-jails.yml
   :language: yaml+jinja

Playbook output - Create jails
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts -i iocage.ini pb-create-jails.yml

.. literalinclude:: out/out-06.txt
   :language: yaml+jinja
   :force:

Graph
^^^^^

.. code-block:: console

   (env) > ansible-inventory -i hosts --graph

.. literalinclude:: out/out-07.txt
   :language: console

Jails
^^^^^

.. code-block:: console

   shell> ssh admin@iocage_06 sudo iocage list -l

.. literalinclude:: out/out-08.txt
   :language: console

Playbook pb-logserver-test.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-logserver-test.yml
   :language: yaml+jinja

Playbook output - Test Log Server
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts -e debug=true pb-logserver-test.yml

.. literalinclude:: out/out-09.txt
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

.. literalinclude:: out/out-10.txt
   :language: yaml+jinja
   :force:

.. hint::

   Use the `lnav(1)`_ utility on the ``log-server`` to display all log
   files in the ``/var/log/remote`` directory::

     shell> iocage console log-server
     root@log-server:~ # lnav -r /var/log/remote/
