f.. _example_361:

361 Configure lagg loadbalance
------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: network; Example 361
   single: lagg; Example 361
   single: lagg loadbalance; Example 361
   single: laggproto; Example 361
   single: laggport; Example 361
   single: fn_cloned_interfaces; Example 361
   single: fn_ifconfig_lagg0; Example 361
   single: role vbotka.freebsd.network; Example 361
   single: vbotka.freebsd.network; Example 361
   single: role vbotka.freebsd.postinstall; Example 361
   single: vbotka.freebsd.postinstall; Example 361
   single: /etc/resolv.conf; Example 361
   single: /etc/resolvconf.conf; Example 361
   single: pb-postinstall.yml; Example 361
   single: pb-network.yml; Example 361

Use case
^^^^^^^^

Use the role `vbotka.freebsd.network`_ to configure `lagg`_ ``loadbalance``.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── host_vars
  │   └── iocage_03.yml
  ├── iocage.ini
  ├── pb-network.yml
  └── pb-postinstall.yml

Synopsis
^^^^^^^^

* The Ansible controller connects to the iocage host ``iocage_03`` at IP
  10.1.0.17 configured in ``/etc/rc.conf`` of the managed node:

  .. code-block:: ini

     defaultrouter="10.1.0.10"
     gateway_enable="YES"
     cloned_interfaces="bridge0"
     create_args_bridge0="addm em0"
     ifconfig_bridge0="inet 10.1.0.17/24"
     ifconfig_em0="up -tso -vlanhwtso"

* The nameserver is 10.1.0.1:

  .. code-block:: console

     shell> cat /etc/resolv.conf
     nameserver 10.1.0.1

     shell> cat /etc/resolvconf.conf
     resolvconf="NO"

* In the playbook ``pb-postinstall.yml`` on ``iocage_03``, import ``resolvconf``
  from `vbotka.freebsd.postinstall`_ to configure ``/etc/resolvconf.conf`` and
  set the nameserver in ``/etc/resolv.conf`` to ``10.1.0.1``.

* In the playbook ``pb-network.yml`` on ``iocage_03``, use
  `vbotka.freebsd.network`_ to configure ``lagg0`` load balancing across ``ue0``
  and ``ue1``.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.network`_
* Role `vbotka.freebsd.postinstall`_
* Root privileges on the managed nodes

Notes
^^^^^

* The USB NICs ``ue0`` and ``ue1`` are used here for testing. Using them in
  production is not recommended. See the FreeBSD Forum thread `rc.d netif
  restart lagg0`_ to learn about issues with USB NICs.

* For an `HAProxy`_ load balancer, see :ref:`example_436`.

.. note::

   | `vbotka.freebsd.network`_ is the role **network** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_network`_ is the role **freebsd_network** in the namespace `vbotka`_.

.. seealso::

   * `Link Aggregation and Failover`_
   * `Wired Networks`_
   * man `ifconfig(8)`_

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

.. literalinclude:: host_vars/iocage_03.yml
   :language: yaml+jinja
   :caption:

Playbook pb-postinstall.yml
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-postinstall.yml
   :language: yaml+jinja

Playbook output - Configure resolv.conf
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The tasks ``fp_resolvconf`` configure ``/etc/resolvconf.conf`` and
``/etc/resolv.conf`` using the modules ``community.general.sysrc`` and
``ansible.builtin.lineinfile``, respectively. If you are not sure about the
contents of these files, you may want to clean them before applying the
configuration:

.. code-block:: yaml+jinja

   fp_resolvconf_conf_clean: true
   fp_resolv_conf_clean: true

This makes the play non-idempotent. The defaults are ``false``. To keep the play
idempotent, omit these variables.

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t fp_resolvconf \
                            -e fp_resolvconf_conf_clean=true \
                            -e fp_resolv_conf_clean=true \
                            pb-postinstall.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook pb-network.yml
^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-network.yml
   :language: yaml+jinja

Playbook output - Configure loadbalance
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-network.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Result
^^^^^^

MAC addresses are sanitized.

.. code-block:: console

   shell> ssh admin@10.1.0.17 ifconfig lagg0

.. literalinclude:: out/out-03.txt
   :language: console
