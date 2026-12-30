.. _example_421:

421 Role vbotka.freebsd.apache Virtual Host
-------------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: Apache Virtual Host; Example 421
   single: Apache HTTP Server; Example 421
   single: apache24; Example 421
   single: template ansible-apache; Example 421
   single: ansible-apache; Example 421
   single: role vbotka.freebsd.apache; Example 421
   single: vbotka.freebsd.apache; Example 421
   single: apache_vhosts; Example 421
   single: apache_ssl; Example 421
   single: certificate; Example 421
   single: SSL certificate; Example 421
   single: role vbotka.freebsd.certificate; Example 421
   single: vbotka.freebsd.certificate; Example 421
   single: inventory vbotka.freebsd.iocage2; Example 421
   single: connection vbotka.freebsd.jailexec; Example 421

Use case
^^^^^^^^

Use the role `vbotka.freebsd.certificate`_ to create an `SSL certificate`_. Use
the role `vbotka.freebsd.apache`_ to configure `Apache HTTP Server Virtual
Host`_ ``www.foo.bar``.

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
  │   └── www_3
  │       ├── apache.yml
  │       └── certificate.yml
  ├── iocage.ini
  ├── pb-apache.yml
  ├── pb-certificate.yml
  └── pb-data.yml

Synopsis
^^^^^^^^

* On ``iocage_06``, in the playbook :ref:`ug_pb-iocage-ansible-clients`,
  create and start the jail ``www-3`` (alias ``www_3``) from the template
  ``ansible-apache``.

* On ``www_3``:

  * In the playbook ``pb-certificate.yml``, use the role
    `vbotka.freebsd.certificate`_ to create a self-signed `SSL certificate`_
    for ``www-3`` and ``www.foo.bar``.
  * In the playbook ``pb-data.yml``, create data for ``www.foo.bar``.
  * In the playbook ``pb-apache.yml``, use the role
    `vbotka.freebsd.apache`_ to configure and start the `Apache HTTP Server
    Virtual Host`_ ``www.foo.bar``.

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

* In ``host_vars/www_3/apache.yml``, ``apache_install: false`` disables package
  installation in `vbotka.freebsd.apache`_ because `www/apache24_` is already
  installed in the ``ansible-apache`` template (:ref:`example_209`).

* ``pb-certificate.yml`` installs the required `security/py-cryptography`_,
  `security/py-pyopenssl`_, `security/py-acme`_, and
  `security/py-acme-tiny`_ packages and generates self-signed certificates
  for ``www-3`` and ``www.foo.bar`` under ``/usr/local/etc/ssl/``.

* ``pb-data.yml`` copies ``/usr/local/www/apache24/data/`` to
  ``/usr/local/www/apache24/data-foo-bar`` before ``pb-apache.yml`` enables
  the virtual host.

* ``hosts/99_constructed.yml`` configures
  :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>` to manage ``www_3``
  from ``iocage_06`` without requiring SSH access inside the jail.

.. note::

   | `vbotka.freebsd.apache`_ is the role **apache** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_apache`_ is the role **freebsd_apache** in the namespace `vbotka`_.
   | `vbotka.freebsd.certificate`_ is the role **certificate** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_certificate`_ is the role **freebsd_certificate** in the namespace `vbotka`_.

.. seealso::

   * `FreeBSD Handbook 33.9. Apache HTTP Server`_
   * `FreeBSD Handbook 33.9.2. Virtual Hosting`_
   * `Apache HTTP Server Virtual Host`_
   * `Apache HTTP Server - SSL/TLS Strong Encryption`_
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

.. literalinclude:: host_vars/www_3/apache.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/www_3/certificate.yml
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

Playbook pb-data.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-data.yml
   :language: yaml+jinja

Playbook output - Create data for Apache
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-data.yml

.. literalinclude:: out/out-08.txt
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

.. literalinclude:: out/out-09.txt
   :language: yaml+jinja
   :force:

Results
^^^^^^^

* Test the configuration:

  .. literalinclude:: out/out-10.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-3 service apache24 configtest

* Test that the server is running:

  .. literalinclude:: out/out-11.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-3 service apache24 status

* Test that the server is working (see the IP in the list of jails):

  .. code-block:: console
     :caption: [iocage_06]# lynx <IP>

     It works!

* Test SSL:

  .. code-block:: console
     :caption: [iocage_06]# lynx https://<IP>

     It works!

  .. note::

     The browser will complain about the self-signed certificate.

* In a browser, open the page ``https://www.foo.bar/``. If the URL
  resolves, the content should be::

    It works!
