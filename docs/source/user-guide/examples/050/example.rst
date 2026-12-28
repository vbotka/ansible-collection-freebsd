.. _example_050:

050 Connection jailexec
-----------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: connection vbotka.freebsd.jailexec; Example 050
   single: vbotka.freebsd.jailexec; Example 050
   single: jailexec; Example 050

Use case
^^^^^^^^

Test the connection plugin :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── hosts
  └── pb.yml

Synopsis
^^^^^^^^

* On the managed node ``iocage_05``:

  * Manually create and start jails.

* On the control node:

  * Manually add the jail UUIDs and ``ansible_jail_*`` variables to the
    inventory file ``hosts``.
  * In the playbook ``pb.yml``, test the connection to the jails.

Requirements
^^^^^^^^^^^^

* :ref:`ug_connection_jailexec`
* Templates created in :ref:`example_202`

Notes
^^^^^

* ``ansible_jail_name`` is omitted from ``hosts`` because
  :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>` defaults it to
  ``inventory_hostname`` (the jail UUIDs in ``[test]``).
* Because ``ansible_jail_privilege_escalation=sudo`` is set, ``ansible_user``
  (``admin``) needs ``sudo`` privileges on ``iocage_05`` to run ``jexec(8)``.

Manually create the jails
^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   [iocage_05]# iocage create --short -c 3 -t ansible-client dhcp=1 vnet=1 boot=1

   [iocage_05]# iocage list -h
   30   2756b146        up      14.5-RELEASE    DHCP
   28   2e117f73        up      14.5-RELEASE    DHCP
   29   49f92d2a        up      14.5-RELEASE    DHCP
   None ansible-test    down    14.5-RELEASE    DHCP

.. seealso::

   * :ref:`ug_qa_jid_persistent`

hosts
^^^^^

.. literalinclude:: hosts
   :language: ini
   :emphasize-lines: 2-4, 9-11

.. hint::

   For dynamic assignment of the connection variables ``ansible_jail_*`` see:

   * Best practice :ref:`ug_bp_connection_jailexec`
   * :ref:`example_442`

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Playbook pb.yml
^^^^^^^^^^^^^^^

.. literalinclude:: pb.yml
   :language: yaml+jinja

Playbook output - Test the connection
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:
