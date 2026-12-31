.. _example_440:

440 Configure DHCP and pf
-------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: DHCP; Example 440
   single: isc-dhcpd; Example 440
   single: /usr/local/etc/dhcpd.conf; Example 440
   single: bridge; Example 440
   single: wlan; Example 440
   single: pf; Example 440
   single: /etc/pf.conf; Example 440
   single: pf port redirection; Example 440
   single: port redirection; Example 440
   single: redirection of ports; Example 440
   single: firewall; Example 440
   single: NAT; Example 440
   single: blacklistd; Example 440
   single: fail2ban; Example 440
   single: sshguard; Example 440
   single: role vbotka.freebsd.dhcp; Example 440
   single: role vbotka.freebsd.pf; Example 440
   single: vbotka.freebsd.dhcp; Example 440
   single: vbotka.freebsd.pf; Example 440

Use case
^^^^^^^^

Use the role `vbotka.freebsd.dhcp`_ to configure `DHCP`_. Use the role
`vbotka.freebsd.pf`_ to configure `Packet Filter (PF)`_. Configure `NAT`_ and
`redirect ports`_ from the local network to SSH services in the jails.

See the best practice :ref:`ug_bp_connection_ssh_rdr`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── files
  │   └── pf-rdr-ssh.conf
  ├── host_vars
  │   └── iocage_05
  │       ├── dhcp.yml
  │       └── pf.yml
  ├── iocage.ini
  ├── pb-dhcp.yml
  ├── pb-pf-setup.yml
  ├── pb-pf.yml
  └── templates
      └── default.conf.j2

Synopsis
^^^^^^^^

* The Ansible controller connects to ``iocage_05`` on the interface configured
  in ``/etc/rc.conf``:

  .. code-block:: ini

     gateway_enable="YES"
     defaultrouter="192.168.0.1"
     cloned_interfaces="bridge0"
     ifconfig_bridge0="inet 172.16.95.1/24"
     wlans_iwm0="wlan0"
     create_args_wlan0="country US"
     ifconfig_wlan0="WPA SYNCDHCP"
     dhcpd_ifaces="bridge0"

* On ``localhost``, in the playbook ``pb-pf-setup.yml``, generate
  ``files/pf-rdr-ssh.conf`` from ``templates/default.conf.j2``.

* On ``iocage_05``:

  * In the playbook ``pb-dhcp.yml``, use the role `vbotka.freebsd.dhcp`_
    to configure:

    * Subnet ``172.16.95.0/24``
    * Routers ``[172.16.95.1]``
    * Range ``100``–``199``

  * In the playbook ``pb-pf.yml``, use the role `vbotka.freebsd.pf`_ to:

    * Configure `blacklistd`_, `fail2ban`_, and `sshguard`_.
    * Configure `NAT`_.
    * Log all blocked packets.
    * Allow SSH (``22``), HTTP (``80``), HTTPS (``443``), and ``8404``
      (HAProxy) from the external network.
    * Pass traffic from ``localnet`` and the jails' `VNET`_ to any
      destination.
    * `Redirect SSH ports`_ to jails using ``files/pf-rdr-ssh.conf``.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.dhcp`_
* Role `vbotka.freebsd.pf`_
* Root privileges on the managed nodes

Notes
^^^^^

* Adjust the following settings to match your network environment:

  * ``/etc/rc.conf``:

    * interface
    * bridge
    * defaultrouter

  * ``dhcp.yml``:

    * ``bsd_dhcpd_subnet``
    * ``bsd_dhcpd_subnet_from``
    * ``bsd_dhcpd_subnet_to``
    * ``bsd_dhcpd_routers``

  * ``pf.yml``:

    * ``pf_local_net``
    * ``pf_jail_net``
    * ``pf_ssh_redirect_ports``

.. note::

   | `vbotka.freebsd.dhcp`_ is the role **dhcp** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_dhcp`_ is the role **freebsd_dhcp** in the namespace `vbotka`_.
   | `vbotka.freebsd.pf`_ is the role **pf** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_pf`_ is the role **freebsd_pf** in the namespace `vbotka`_.

.. seealso::

   * FreeBSD Handbook `Installing and Configuring a DHCP Server`_
   * FreeBSD Handbook `Firewalls`_
   * FreeBSD Forum `pf and bridge`_
   * man `if_bridge(4)`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/iocage_05/dhcp.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_05/pf.yml
   :language: yaml+jinja
   :caption:

Playbook pb-dhcp.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-dhcp.yml
   :language: yaml+jinja

Playbook output - Install DHCP packages
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t bsd_dhcpd_packages -e bsd_dhcpd_install=true \
                            pb-dhcp.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook output - Configure DHCP
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-dhcp.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

templates
^^^^^^^^^

.. literalinclude:: templates/default.conf.j2
   :language: jinja
   :caption:

Playbook pb-pf-setup.yml
^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-pf-setup.yml
   :language: yaml+jinja

Playbook output - Create files
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-pf-setup.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:

files
^^^^^

.. literalinclude:: files/pf-rdr-ssh.conf
   :lines: 1-4
   :language: console
   :caption:

.. note::

   * The above listing is limited to the first 4 lines.

Playbook pb-pf.yml
^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-pf.yml
   :language: yaml+jinja

Playbook output - Install PF packages
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t pf_packages -e pf_install=true \
                            pb-pf.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Playbook output - Configure pf
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-pf.yml

.. literalinclude:: out/out-05.txt
   :language: yaml+jinja
   :force:

Results
^^^^^^^

isc-dhcpd status
""""""""""""""""

.. literalinclude:: out/out-07.txt
   :language: console
   :caption: [iocage_05]# service isc-dhcpd status

/usr/local/etc/dhcpd.conf
"""""""""""""""""""""""""

.. literalinclude:: out/out-08.txt
   :language: text
   :caption: [iocage_05]# cat /usr/local/etc/dhcpd.conf

pf status
"""""""""

.. literalinclude:: out/out-09.txt
   :language: console
   :caption: [iocage_05]# service pf status

/etc/pf.conf
""""""""""""

.. literalinclude:: out/out-10.txt
   :language: text
   :caption: [iocage_05]# cat /etc/pf.conf

.. note::

   To connect via SSH to a jail (for example, a jail at IP 172.16.95.114), run::

     shell> ssh -p 2314 admin@iocage_05
