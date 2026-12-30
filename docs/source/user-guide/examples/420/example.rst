.. _example_420:

420 Role vbotka.freebsd.apache
------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: Apache HTTP Server; Example 420
   single: apache24; Example 420
   single: template ansible-apache; Example 420
   single: ansible-apache; Example 420
   single: role vbotka.freebsd.apache; Example 420
   single: vbotka.freebsd.apache; Example 420
   single: inventory vbotka.freebsd.iocage2; Example 420
   single: connection vbotka.freebsd.jailexec; Example 420
   single: apache_install; Example 420
   single: apache_directory_blocks; Example 420

Use case
^^^^^^^^

Use the role `vbotka.freebsd.apache`_ to configure `Apache HTTP Server`_.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── hosts
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── host_vars
  │   ├── iocage_06
  │   │   └── apache.yml
  │   └── www_1
  │       └── apache.yml
  ├── iocage.ini
  └── pb-apache.yml

Synopsis
^^^^^^^^

* On ``iocage_06``, in the playbook :ref:`ug_pb-iocage-ansible-clients`,
  create and start the jail ``www-1`` (alias ``www_1``) from the template
  ``ansible-apache``.

* On ``www_1``, in the playbook ``pb-apache.yml``, use the role
  `vbotka.freebsd.apache`_ to configure and start the
  `Apache HTTP Server`_.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.apache`_
* Playbook :ref:`ug_pb-iocage-ansible-clients`
* :ref:`ug_inventory_iocage2`
* :ref:`ug_connection_jailexec`
* Template ``ansible-apache`` created in :ref:`example_209`
* Root privileges on the managed nodes

Notes
^^^^^

* In ``host_vars/www_1/apache.yml``, ``apache_install: false`` disables package
  installation in `vbotka.freebsd.apache`_ because `www/apache24`_ is already
  installed in the ``ansible-apache`` template (:ref:`example_209`).

* ``apache_confd: false`` skips managing ``conf.d`` files; only
  ``/usr/local/etc/apache24/httpd.conf`` and
  ``/usr/local/etc/apache24/Includes/usr-local-www-apache-data.conf`` are
  configured.

* ``hosts/99_constructed.yml`` configures
  :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>` to manage ``www_1``
  from ``iocage_06`` without requiring SSH access inside the jail (an
  alternative ``ssh`` configuration using ``iocage_hooks.0`` is included as
  comments).

.. note::

   | `vbotka.freebsd.apache`_ is the role **apache** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_apache`_ is the role **freebsd_apache** in the namespace `vbotka`_.

.. seealso::

   * `FreeBSD Handbook 33.9. Apache HTTP Server`_
   * `Apache HTTP Server`_
   * man `iocage(8)`_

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

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/iocage_06/apache.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/www_1/apache.yml
   :language: yaml+jinja
   :caption:

Create and start jails
^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t clone -e clone=true \
                            -e debug=true -e debug2=true \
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
   :caption: [iocage_06]# iocage list -l

Playbook pb-apache.yml
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-apache.yml
   :language: yaml+jinja

Playbook output - Configure and start Apache
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-apache.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Results
^^^^^^^

* Test the configuration:

  .. literalinclude:: out/out-05.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-1 service apache24 configtest

* Test that the server is running:

  .. literalinclude:: out/out-06.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-1 service apache24 status

* Test that the server is working (see the IP in the list of jails):

  .. code-block:: console
     :caption: [iocage_06]# lynx <IP>

     It works!
