.. _example_423:

423 Role vbotka.freebsd.apache Poudriere
----------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: Poudriere; Example 423
   single: Apache Virtual Host; Example 423
   single: Apache HTTP Server; Example 423
   single: apache24; Example 423
   single: template ansible-apache; Example 423
   single: ansible-apache; Example 423
   single: role vbotka.freebsd.apache; Example 423
   single: vbotka.freebsd.apache; Example 423
   single: certificate; Example 423
   single: SSL certificate; Example 423
   single: role vbotka.freebsd.certificate; Example 423
   single: vbotka.freebsd.certificate; Example 423
   single: inventory vbotka.freebsd.iocage2; Example 423
   single: connection vbotka.freebsd.jailexec; Example 423
   single: fstab; Example 423
   single: mount; Example 423
   single: nullfs; Example 423
   single: iocage allow_mount; Example 423
   single: iocage allow_mount_zfs; Example 423
   single: iocage jail_zfs; Example 423
   single: allow_mount; Example 423
   single: allow_mount_zfs; Example 423
   single: jail_zfs; Example 423

Use case
^^^^^^^^

Mount the host directory ``/usr/local/poudriere`` in the jail. Use the role
`vbotka.freebsd.certificate`_ to create an `SSL certificate`_ for
``build.foo.bar``. Use the role `vbotka.freebsd.apache`_ to configure an `Apache
HTTP Server Virtual Host`_ ``build.foo.bar`` to access ``/usr/local/poudriere``.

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
  │   └── www_5
  │       ├── apache.yml
  │       └── certificate.yml
  ├── iocage.ini
  ├── pb-apache.yml
  └── pb-certificate.yml

Synopsis
^^^^^^^^

* On ``iocage_06``, in the playbook :ref:`ug_pb-iocage-ansible-clients`:

  * Create and start the jail ``www-5`` (alias ``www_5``) from the template
    ``ansible-apache``.
  * Mount the host directory ``/usr/local/poudriere`` read-only inside
    ``www-5`` via ``nullfs``.

* On ``www_5``:

  * In the playbook ``pb-certificate.yml``, use the role
    `vbotka.freebsd.certificate`_ to create a self-signed `SSL certificate`_
    for ``www-5`` and ``build.foo.bar``.
  * In the playbook ``pb-apache.yml``, use the role
    `vbotka.freebsd.apache`_ to configure and start the `Apache HTTP Server
    Virtual Host`_ ``build.foo.bar``.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.apache`_
* Role `vbotka.freebsd.certificate`_
* Playbook :ref:`ug_pb-iocage-ansible-clients`
* :ref:`ug_inventory_iocage2`
* :ref:`ug_connection_jailexec`
* Template ``ansible-apache`` created in :ref:`example_209`
* Root privileges on the managed nodes

Notes
^^^^^

* In ``host_vars/iocage_06/apache.yml``, ``fstab`` mounts
  ``/usr/local/poudriere`` from ``iocage_06`` read-only (``nullfs ro``) into
  ``/usr/local/poudriere`` inside ``www-5`` (with ``allow_mount``,
  ``allow_mount_zfs``, and ``jail_zfs`` enabled).

* In ``host_vars/www_5/apache.yml``, ``apache_install: false`` disables
  package installation in `vbotka.freebsd.apache`_ because `www/apache24`_ is
  already installed in the ``ansible-apache`` template (:ref:`example_209`).

* ``pb-certificate.yml`` installs `security/py-cryptography`_,
  `security/py-pyopenssl`_, `security/py-acme`_, and
  `security/py-acme-tiny`_, and creates ``/usr/local/etc/ssl/www-5.crt``
  and ``/usr/local/etc/ssl/www-5.key`` owned by ``www:www``.

* ``hosts/99_constructed.yml`` configures
  :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>` to manage ``www_5``
  from ``iocage_06`` without requiring SSH access inside the jail.

.. note::

   | `vbotka.freebsd.apache`_ is the role **apache** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_apache`_ is the role **freebsd_apache** in the namespace `vbotka`_.
   | `vbotka.freebsd.certificate`_ is the role **certificate** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_certificate`_ is the role **freebsd_certificate** in the namespace `vbotka`_.

.. seealso::

   * `How Do I Mount Host Datasets Inside Jails`_
   * `FreeBSD Handbook 33.9. Apache HTTP Server`_
   * `FreeBSD Handbook 33.9.2. Virtual Hosting`_
   * `Apache HTTP Server Virtual Host`_
   * `Apache HTTP Server - SSL/TLS Strong Encryption`_
   * man `iocage(8)`_
   * :ref:`example_390`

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

.. literalinclude:: host_vars/www_5/apache.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/www_5/certificate.yml
   :language: yaml+jinja
   :caption:

Create and start jails
^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t clone -e clone=true \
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

Playbook pb-certificate.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-certificate.yml
   :language: yaml+jinja

Playbook output - Display variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts \
                            -t certificate_debug -e certificate_debug=true \
                            pb-certificate.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Playbook output - Setup
^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts -t certificate_setup pb-certificate.yml

.. literalinclude:: out/out-05.txt
   :language: yaml+jinja
   :force:

Playbook output - Create certificate
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts -t certificate_openssl pb-certificate.yml

.. literalinclude:: out/out-06.txt
   :language: yaml+jinja
   :force:

Playbook output - Display status
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts -t certificate_openssl_stat pb-certificate.yml

.. literalinclude:: out/out-07.txt
   :language: yaml+jinja
   :force:

Playbook pb-apache.yml
^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-apache.yml
   :language: yaml+jinja

Playbook output - Configure and start Apache
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-apache.yml

.. literalinclude:: out/out-08.txt
   :language: yaml+jinja
   :force:

Results
^^^^^^^

* Test the configuration:

  .. literalinclude:: out/out-09.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-5 service apache24 configtest

* Test that the server is running:

  .. literalinclude:: out/out-10.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-5 service apache24 status

* If the URL resolves, open the logs. For example:

  ``https://build.foo.bar/logs/bulk/143amd64-default-devel/2025-08-12_13h34m10s/build.html``

.. image:: screenshot_build.png
   :width: 100%
   :align: center
