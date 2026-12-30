.. _example_422:

422 Role vbotka.freebsd.apache PHP
----------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: PHP; Example 422
   single: Apache PHP; Example 422
   single: mod_php; Example 422
   single: mod_mpm_prefork; Example 422
   single: Apache HTTP Server; Example 422
   single: apache24; Example 422
   single: template ansible-apache; Example 422
   single: ansible-apache; Example 422
   single: role vbotka.freebsd.apache; Example 422
   single: vbotka.freebsd.apache; Example 422
   single: inventory vbotka.freebsd.iocage2; Example 422
   single: connection vbotka.freebsd.jailexec; Example 422
   single: freebsd_pkgng_jail; Example 422
   single: freebsd_pkgng_delegate; Example 422

Use case
^^^^^^^^

Use the role `vbotka.freebsd.apache`_ to configure `PHP`_ in `Apache HTTP Server`_.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── files
  │   └── info.php
  ├── hosts
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── host_vars
  │   ├── iocage_06
  │   │   └── apache.yml
  │   └── www_4
  │       └── apache.yml
  ├── iocage.ini
  ├── pb-apache.yml
  └── pb-data.yml

Synopsis
^^^^^^^^

* On ``iocage_06``, in the playbook :ref:`ug_pb-iocage-ansible-clients`,
  create and start the jail ``www-4`` (alias ``www_4``) from the template
  ``ansible-apache``.

* On ``www_4``:

  * In the playbook ``pb-data.yml``, copy ``files/info.php`` to
    ``/usr/local/www/apache24/data/info.php``.

  * In the playbook ``pb-apache.yml``, use the role `vbotka.freebsd.apache`_ to
    install `www/mod_php85`_, configure `PHP`_ in `Apache HTTP Server`_, and
    restart the service.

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

* In ``host_vars/www_4/apache.yml``, ``apache_install: true`` installs
  `www/mod_php85`_ (delegated from ``www_4`` to ``iocage_06`` via
  ``freebsd_pkgng_delegate`` and ``freebsd_pkgng_jail``), while `www/apache24`_
  itself is already installed in the ``ansible-apache`` template
  (:ref:`example_209`).

* ``apache_confd: true`` configures
  ``/usr/local/etc/apache24/modules.d/001_mod-php.conf``, and
  ``mod_mpm_prefork`` is enabled in ``httpd.conf`` as required by
  ``mod_php``.

* ``hosts/99_constructed.yml`` configures
  :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>` to manage ``www_4``
  from ``iocage_06`` without requiring SSH access inside the jail.

.. note::

   | `vbotka.freebsd.apache`_ is the role **apache** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_apache`_ is the role **freebsd_apache** in the namespace `vbotka`_.

.. seealso::

   * `FreeBSD Handbook 33.9. Apache HTTP Server`_
   * `FreeBSD Handbook 33.9.3.3. mod_php`_
   * `Apache HTTP Server`_
   * `PHP manual Apache PHP`_
   * `PHP manual phpinfo`_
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

.. literalinclude:: host_vars/www_4/apache.yml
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

Playbook pb-data.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-data.yml
   :language: yaml+jinja

Playbook output - Create data/info.php
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-data.yml

.. literalinclude:: out/out-04.txt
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

.. literalinclude:: out/out-05.txt
   :language: yaml+jinja
   :force:

Results
^^^^^^^

* Test the configuration:

  .. literalinclude:: out/out-06.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-4 service apache24 configtest

* Test that the server is running:

  .. literalinclude:: out/out-07.txt
     :language: console
     :caption: [iocage_06]# iocage exec www-4 service apache24 status

* In a browser, open the page ``http://www-4/info.php``. If the URL
  resolves, the content should look similar to the screenshot below.

.. image:: screenshot_php.png
   :width: 100%
   :align: center
