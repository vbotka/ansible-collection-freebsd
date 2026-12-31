.. _example_437:

437 Role vbotka.freebsd.haproxy (swarm)
---------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: swarms; Example 437
   single: swarms create from templates; Example 437
   single: pb_iocage_ansible_clients.yml; Example 437
   single: HAProxy; Example 437
   single: role vbotka.freebsd.haproxy; Example 437
   single: vbotka.freebsd.haproxy; Example 437
   single: Nginx; Example 437
   single: role vbotka.freebsd.nginx; Example 437
   single: vbotka.freebsd.nginx; Example 437
   single: template ansible-nginx; Example 437
   single: ansible-nginx; Example 437
   single: inventory vbotka.freebsd.iocage2; Example 437
   single: connection vbotka.freebsd.jailexec; Example 437
   single: json_query; Example 437

Use case
^^^^^^^^

Use the `iocage template`_ ``ansible-nginx`` to create jails in a ``swarm``.
Use the role `vbotka.freebsd.nginx`_ to configure and run `Nginx`_ servers.  Use
the role `vbotka.freebsd.haproxy`_ to configure and run `HAProxy`_ to
load-balance the `Nginx`_ cluster.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── group_vars
  │   ├── all
  │   │   ├── project-hosts.yml
  │   │   └── swarms.yml
  │   ├── iocage
  │   │   └── haproxy.yml
  │   └── nginx
  │       └── nginx.yml
  ├── hosts
  │   ├── 05_iocage2.yml
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── iocage.ini
  ├── pb-haproxy.yml
  ├── pb-nginx.yml
  ├── templates
  │   └── index.html.j2
  └── test-haproxy.sh

Synopsis
^^^^^^^^

* On the managed nodes:

  * Use the playbook :ref:`ug_pb-iocage-ansible-clients` to create and start
    jails in a ``swarm`` from ``ansible-nginx``.

  * In the playbook ``pb-haproxy.yml``, use the role `vbotka.freebsd.haproxy`_
    to install, configure, and start the `HAProxy`_ load balancer.

* In the inventory group ``nginx``, in the playbook ``pb-nginx.yml``:

  * Use the role `vbotka.freebsd.nginx`_ to configure and start the `Nginx`_
    cluster.

  * Create ``/usr/local/www/nginx/index.html`` from ``templates/index.html.j2``.

* On the control node, use ``test-haproxy.sh`` to verify round-robin load
  balancing across the `HAProxy`_ frontends.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.haproxy`_
* Role `vbotka.freebsd.nginx`_
* Playbook :ref:`ug_pb-iocage-ansible-clients`
* :ref:`ug_inventory_iocage2`
* :ref:`ug_connection_jailexec`
* ``haproxy`` user, group, and login class created in :ref:`example_312`
* Template ``ansible-nginx`` created in :ref:`example_435`
* Root privileges on the managed nodes

Notes
^^^^^

Differences compared to :ref:`example_436`:

* **Jail creation**: Jails are created in a ``swarm`` using the playbook
  :ref:`ug_pb-iocage-ansible-clients` (with ``-t swarm -e swarm=true
  -e iocage_jails_source=inventory``) and ``group_vars/all/swarms.yml``, instead
  of :ref:`ug_pb-iocage-project-create-from-templates` and
  ``group_vars/all/project.yml``.

* **Inventory for jail creation**: Only ``-i iocage.ini`` is passed when
  creating the jails; the ``hosts`` inventory directory is not required for this
  step.

* **Configuration**: The highlighted lines in ``group_vars/iocage/haproxy.yml``
  show how the ``nginx_cluster_servers`` dictionary is created.

* **jmespath**: The `json_query`_ filter in ``nginx_cluster_vals`` requires the
  Python `jmespath`_ package on the Ansible control node.

.. note::

   | `vbotka.freebsd.haproxy`_ is the role **haproxy** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_haproxy`_ is the role **freebsd_haproxy** in the namespace `vbotka`_.
   | `vbotka.freebsd.nginx`_ is the role **nginx** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_nginx`_ is the role **freebsd_nginx** in the namespace `vbotka`_.

.. seealso::

   * :ref:`example_436`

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

.. literalinclude:: group_vars/all/project-hosts.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/swarms.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/iocage/haproxy.yml
   :language: yaml+jinja
   :caption:
   :emphasize-lines: 9-19

.. literalinclude:: group_vars/nginx/nginx.yml
   :language: yaml+jinja
   :caption:

templates
^^^^^^^^^

.. literalinclude:: templates/index.html.j2
   :language: jinja
   :caption:

Playbook output - Create jails
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t swarm -e swarm=true \
                            -e iocage_jails_source=inventory \
                            vbotka.freebsd.pb_iocage_ansible_clients.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Graph
^^^^^

.. literalinclude:: out/out-02.txt
   :language: console
   :caption: (env) > ansible-inventory -i hosts --graph

Jails
^^^^^

.. literalinclude:: out/out-03.txt
   :language: console
   :caption: [iocage_05] iocage list -l

.. literalinclude:: out/out-04.txt
   :language: console
   :caption: [iocage_06] iocage list -l

Playbook pb-nginx.yml
^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-nginx.yml
   :language: yaml+jinja

Playbook output - Configure Nginx
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-nginx.yml

.. literalinclude:: out/out-05.txt
   :language: yaml+jinja
   :force:

Playbook pb-haproxy.yml
^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-haproxy.yml
   :language: yaml+jinja

Playbook output - Configure HAProxy
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts -i iocage.ini pb-haproxy.yml

.. literalinclude:: out/out-06.txt
   :language: yaml+jinja
   :force:

Results
^^^^^^^

* Test the configuration:

  .. literalinclude:: out/out-07.txt
     :language: console
     :caption: [iocage_05] service haproxy configtest 2>&1

  .. literalinclude:: out/out-08.txt
     :language: console
     :caption: [iocage_06] service haproxy configtest 2>&1

  .. note::

     When the configuration syntax is valid, ``service haproxy configtest`` produces
     no output.

* Test that the server is running:

  .. literalinclude:: out/out-09.txt
     :language: console
     :caption: [iocage_05] service haproxy status 2>&1

  .. literalinclude:: out/out-10.txt
     :language: console
     :caption: [iocage_06] service haproxy status 2>&1

Script test-haproxy.sh
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: test-haproxy.sh
   :language: bash

Script output - Test HAProxy
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: out/out-11.txt
   :language: console
   :caption: [iocage_05] test-haproxy.sh 172.16.95.1

.. literalinclude:: out/out-12.txt
   :language: console
   :caption: [iocage_06] test-haproxy.sh 172.16.99.1
