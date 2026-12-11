.. _ug_inventory_iocage_basics:

Basics
^^^^^^

As root on the ``iocage`` host, create three `VNET jails`_ with DHCP interfaces
from the template ``ansible-client``:

.. code-block:: console
   :emphasize-lines: 1,3,5

   shell> iocage create --template ansible-client --name srv_1 bpf=1 dhcp=1 vnet=1
   srv_1 successfully created!
   shell> iocage create --template ansible-client --name srv_2 bpf=1 dhcp=1 vnet=1
   srv_2 successfully created!
   shell> iocage create --template ansible-client --name srv_3 bpf=1 dhcp=1 vnet=1
   srv_3 successfully created!

As admin on the control node, list the jails:

.. code-block:: console
   :emphasize-lines: 1

   (env) > ssh admin@10.1.0.73 iocage list -l
   +------+-------+------+-------+------+-----------------+--------------------+-----+----------------+----------+
   | JID  | NAME  | BOOT | STATE | TYPE |     RELEASE     |        IP4         | IP6 |    TEMPLATE    | BASEJAIL |
   +======+=======+======+=======+======+=================+====================+=====+================+==========+
   | None | srv_1 | off  | down  | jail | 14.2-RELEASE-p3 | DHCP (not running) | -   | ansible-client | no       |
   +------+-------+------+-------+------+-----------------+--------------------+-----+----------------+----------+
   | None | srv_2 | off  | down  | jail | 14.2-RELEASE-p3 | DHCP (not running) | -   | ansible-client | no       |
   +------+-------+------+-------+------+-----------------+--------------------+-----+----------------+----------+
   | None | srv_3 | off  | down  | jail | 14.2-RELEASE-p3 | DHCP (not running) | -   | ansible-client | no       |
   +------+-------+------+-------+------+-----------------+--------------------+-----+----------------+----------+

Create the inventory configuration file ``hosts/02_iocage.yml``:

.. code-block:: yaml

   plugin: vbotka.freebsd.iocage
   host: 10.1.0.73
   user: admin

Display the inventory:

.. code-block:: console

   (env) > ansible-inventory -i hosts/02_iocage.yml --list --yaml

.. code-block:: yaml

   all:
     children:
       ungrouped:
         hosts:
           srv_1:
             iocage_basejail: 'no'
             iocage_boot: 'off'
             iocage_ip4: '-'
             iocage_ip4_dict:
               ip4: []
               msg: DHCP (not running)
             iocage_ip6: '-'
             iocage_jid: None
             iocage_name: srv_1
             iocage_release: 14.2-RELEASE-p3
             iocage_state: down
             iocage_template: ansible-client
             iocage_type: jail
           srv_2:
             iocage_basejail: 'no'
             iocage_boot: 'off'
             iocage_ip4: '-'
             iocage_ip4_dict:
               ip4: []
               msg: DHCP (not running)
             iocage_ip6: '-'
             iocage_jid: None
             iocage_name: srv_2
             iocage_release: 14.2-RELEASE-p3
             iocage_state: down
             iocage_template: ansible-client
             iocage_type: jail
           srv_3:
             iocage_basejail: 'no'
             iocage_boot: 'off'
             iocage_ip4: '-'
             iocage_ip4_dict:
               ip4: []
               msg: DHCP (not running)
             iocage_ip6: '-'
             iocage_jid: None
             iocage_name: srv_3
             iocage_release: 14.2-RELEASE-p3
             iocage_state: down
             iocage_template: ansible-client
             iocage_type: jail

Alternatively, create `Shared IP jails`_:


List the jails:

.. code-block:: console
   :emphasize-lines: 1,3,5

   shell> iocage create --template ansible-client --name srv_1 ip4_addr="em0|10.1.0.101/24"
   srv_1 successfully created!
   shell> iocage create --template ansible-client --name srv_2 ip4_addr="em0|10.1.0.102/24"
   srv_2 successfully created!
   shell> iocage create --template ansible-client --name srv_3 ip4_addr="em0|10.1.0.103/24"
   srv_3 successfully created!

.. code-block:: console
   :emphasize-lines: 1

   shell> iocage list -l
   +------+-------+------+-------+------+-----------------+-------------------+-----+----------------+----------+
   | JID  | NAME  | BOOT | STATE | TYPE |     RELEASE     |        IP4        | IP6 |    TEMPLATE    | BASEJAIL |
   +======+=======+======+=======+======+=================+===================+=====+================+==========+
   | None | srv_1 | off  | down  | jail | 14.2-RELEASE-p3 | em0|10.1.0.101/24 | -   | ansible-client | no       |
   +------+-------+------+-------+------+-----------------+-------------------+-----+----------------+----------+
   | None | srv_2 | off  | down  | jail | 14.2-RELEASE-p3 | em0|10.1.0.102/24 | -   | ansible-client | no       |
   +------+-------+------+-------+------+-----------------+-------------------+-----+----------------+----------+
   | None | srv_3 | off  | down  | jail | 14.2-RELEASE-p3 | em0|10.1.0.103/24 | -   | ansible-client | no       |
   +------+-------+------+-------+------+-----------------+-------------------+-----+----------------+----------+

.. hint::

   If ``iocage`` requires specific environment variables, define them
   using the `env`_ parameter:

   .. code-block:: yaml

      plugin: vbotka.freebsd.iocage
      host: 10.1.0.73
      user: admin
      env:
        CRYPTOGRAPHY_OPENSSL_NO_LEGACY: 1
