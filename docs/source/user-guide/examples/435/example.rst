.. _example_435:

435 Role vbotka.freebsd.nginx
-----------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: project; Example 435
   single: Nginx; Example 435
   single: nginx_install; Example 435
   single: pb_iocage_project_create_from_templates.yml; Example 435
   single: role vbotka.freebsd.iocage_template; Example 435
   single: vbotka.freebsd.iocage_template; Example 435
   single: role vbotka.freebsd.nginx; Example 435
   single: vbotka.freebsd.nginx; Example 435
   single: inventory vbotka.freebsd.iocage2; Example 435
   single: connection vbotka.freebsd.jailexec; Example 435
   single: template ansible-nginx; Example 435
   single: ansible-nginx; Example 435

Use case
^^^^^^^^

Create the `iocage template`_ ``ansible-nginx``. Create jails from the
template. Use the role `vbotka.freebsd.nginx`_ to configure `Nginx`_ in the
jails.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── files
  │   ├── dhclient-exit-hooks
  │   └── index.html
  ├── group_vars
  │   ├── all
  │   │   ├── local-pkg-conf.yml
  │   │   ├── project-hosts.yml
  │   │   ├── project.yml
  │   │   ├── templates.yml
  │   │   └── template.yml
  │   └── nginx
  │       └── nginx.yml
  ├── hosts
  │   ├── 05_iocage2.yml
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── host_vars
  │   ├── iocage_05
  │   │   └── release.yml
  │   └── iocage_06
  │       └── release.yml
  ├── iocage.ini
  ├── pb-iocage-template.yml
  ├── pb-nginx.yml
  └── templates
      └── local.conf.j2

Synopsis
^^^^^^^^

* On the managed nodes:

  * In the playbook ``pb-iocage-template.yml``, use the role
    `vbotka.freebsd.iocage_template`_ to create the template ``ansible-nginx``.

  * In the playbook :ref:`ug_pb-iocage-project-create-from-templates`, create
    and start jails from the :ref:`project <ug_concepts_project>`.

* In the inventory group ``nginx``, in the playbook ``pb-nginx.yml``, use the
  role `vbotka.freebsd.nginx`_ to configure and start the `Nginx`_ servers.

Requirements
^^^^^^^^^^^^

* `Role vbotka.freebsd.iocage_template`_
* `Role vbotka.freebsd.nginx`_
* Playbook :ref:`ug_pb-iocage-project-create-from-templates`
* :ref:`ug_inventory_iocage2`
* :ref:`ug_connection_jailexec`
* Package repository created in :ref:`example_322`
* Activated `iocage(8)`_ installation
* Fetched releases
* Root privileges on the managed nodes

Notes
^^^^^

* ``pb-iocage-template.yml`` uses ``group_vars/all/template.yml`` and
  ``group_vars/all/templates.yml`` to build ``ansible-nginx``, configuring
  ``files/dhclient-exit-hooks``, ``files/index.html``,
  ``templates/local.conf.j2`` (pointing to the repository from
  :ref:`example_322`), and pre-installing ``www/nginx-lite``.

* In ``group_vars/nginx/nginx.yml``, ``nginx_install: false`` disables package
  installation in `vbotka.freebsd.nginx`_ because `www/nginx-lite`_ is already
  installed in ``ansible-nginx``.

* ``hosts/99_constructed.yml`` configures
  :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>` to manage the
  jails in group ``nginx`` from ``iocage_05`` and ``iocage_06``.

.. note::

   | `vbotka.freebsd.nginx`_ is the role **nginx** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_nginx`_ is the role **freebsd_nginx** in the namespace `vbotka`_.
   | `vbotka.freebsd.iocage_template`_ is the role **iocage_template** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_iocage_template`_ is the role **freebsd_iocage_template** in the namespace `vbotka`_.

.. seealso::

   * :ref:`example_530`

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

.. literalinclude:: group_vars/all/local-pkg-conf.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/project-hosts.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/project.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/templates.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/template.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/nginx/nginx.yml
   :language: yaml+jinja
   :caption:

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/iocage_05/release.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/release.yml
   :language: yaml+jinja
   :caption:

files
^^^^^

.. literalinclude:: files/dhclient-exit-hooks
   :language: sh
   :caption:

.. literalinclude:: files/index.html
   :language: html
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

Templates
^^^^^^^^^

.. literalinclude:: out/out-02.txt
   :language: console
   :caption: shell> ssh admin@iocage_05 sudo iocage list -lt

.. literalinclude:: out/out-03.txt
   :language: console
   :caption: shell> ssh admin@iocage_06 sudo iocage list -lt

Playbook output - Create jails
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts -i iocage.ini \
                            vbotka.freebsd.pb_iocage_project_create_from_templates.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Graph
^^^^^

.. literalinclude:: out/out-05.txt
   :language: console
   :caption: (env) > ansible-inventory -i hosts --graph

Jails
^^^^^

.. literalinclude:: out/out-06.txt
   :language: console
   :caption: shell> ssh admin@iocage_05 sudo iocage list -l

.. literalinclude:: out/out-07.txt
   :language: console
   :caption: shell> ssh admin@iocage_06 sudo iocage list -l

Playbook pb-nginx.yml
^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-nginx.yml
   :language: yaml+jinja

Playbook output - Configure Nginx
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-nginx.yml

.. literalinclude:: out/out-08.txt
   :language: yaml+jinja
   :force:

Results
^^^^^^^

* Test the configuration:

  .. literalinclude:: out/out-09.txt
     :language: console
     :caption: [iocage_05]# iocage exec www-511 service nginx configtest 2>&1

  .. literalinclude:: out/out-10.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-611 service nginx configtest 2>&1

* Test that the server is running:

  .. literalinclude:: out/out-11.txt
     :language: console
     :caption: [iocage_05]# iocage exec www-511 service nginx status 2>&1

  .. literalinclude:: out/out-12.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-611 service nginx status 2>&1

* Test that the server is working. See the IP in the list of jails. For example:

  .. code-block:: console

     shell> ssh admin@iocage_06 fetch -qo - http://172.16.99.101/
     <!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01//EN" "http://www.w3.org/TR/html4/strict.dtd">
     <html>
     <head>
     <title>It works!</title>
     </head>
     <body>
     <p>It works!</p>
     </body>
     </html>
