.. _example_200:

200 Create jails from iocage templates
--------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: clones; Example 200
   single: ansible-client; Example 200
   single: template ansible-client; Example 200
   single: sudoers; Example 200
   single: pb_iocage_template.yml; Example 200
   single: pb_iocage_ansible_clients.yml; Example 200
   single: inventory vbotka.freebsd.iocage2; Example 200
   single: module vbotka.freebsd.iocage; Example 200
   single: module ansible.posix.authorized_key; Example 200
   single: ansible.posix.authorized_key; Example 200
   single: module ansible.builtin.lineinfile; Example 200
   single: ansible.builtin.lineinfile; Example 200
   single: module community.general.sysrc; Example 200
   single: community.general.sysrc; Example 200
   single: option compose; Example 200
   single: compose; Example 200
   single: option groups; Example 200
   single: act_user; Example 200
   single: act_pk; Example 200
   single: act_sudo; Example 200
   single: act_rcconf; Example 200
   single: pkglist; Example 200
   single: pkgs.json; Example 200
   single: defaultrouter; Example 200

Use case
^^^^^^^^

Create the `iocage template`_ ``ansible-client``. Create jails from the
template. Create variables for `connection plugins`_.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── files
  │   ├── pk_admins.txt
  │   └── pkgs.json
  ├── hosts
  │   ├── 05_iocage2.yml
  │   ├── 06_iocage2.yml
  │   └── 99_constructed.yml
  ├── host_vars
  │   ├── iocage_05
  │   │   └── iocage.yml
  │   └── iocage_06
  │       └── iocage.yml
  ├── iocage.ini
  └── pb-test.yml

Synopsis
^^^^^^^^

* On the managed nodes:

  * In the playbook :ref:`ug_pb-iocage-template`, use the modules:

    * ``vbotka.freebsd.iocage`` to create, start, stop, and convert jails to
      templates.
    * ``vbotka.freebsd.iocage`` exec tasks to create a user and set ``.ssh``
      ownership.
    * ``ansible.posix.authorized_key`` to configure public keys.
    * ``community.general.sysrc`` to configure ``/etc/rc.conf``.
    * ``ansible.builtin.lineinfile`` to configure ``/usr/local/etc/sudoers``.

  * In the playbook :ref:`ug_pb-iocage-ansible-clients`, use the module
    :ref:`vbotka.freebsd.iocage <ug_module_iocage>` to:

    * Create jails from the iocage templates.
    * Start jails.
    * Display the lists of jails.

* In the inventory plugin :ref:`vbotka.freebsd.iocage2
  <ug_inventory_iocage2>`, retrieve the inventory and DHCP hook results.

* In the inventory plugin `ansible.builtin.constructed`_, compose variables
  and create inventory groups for:

  * Connection plugin `ansible.builtin.ssh`_
  * Connection plugin :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>`

* Targeting the jails in the group ``test_200``, in the playbook
  ``pb-test.yml``:

  * Display selected variables and inventory groups.
  * Test the connection to the created jails.

Requirements
^^^^^^^^^^^^

* Playbook :ref:`ug_pb-iocage-template`
* Playbook :ref:`ug_pb-iocage-ansible-clients`
* :ref:`ug_module_iocage`
* :ref:`ug_inventory_iocage2`
* :ref:`ug_connection_jailexec`
* An activated ``iocage`` installation
* Fetched releases
* Root privileges on the managed nodes

Notes
^^^^^

* ``vbotka.freebsd.pb_iocage_template.yml`` and
  ``vbotka.freebsd.pb_iocage_ansible_clients.yml`` are playbooks included in
  the ``vbotka.freebsd`` collection, so they are run by FQCN without local
  copies in the project directory.

.. seealso::

   * `Using Templates`_
   * `Connection methods and details`_
   * `Understanding privilege escalation`_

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
   :emphasize-lines: 6,8-12

.. note::

   The connection plugin :ref:`vbotka.freebsd.jailexec <ug_connection_jailexec>`
   is used to connect to the jails. The variable ``ansible_host`` is used by
   the connection plugin `ansible.builtin.ssh`_ (default).

.. hint::

   If there is a route from your Ansible controller to the jails, comment out
   ``ansible_connection`` and try to connect.

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/iocage_05/iocage.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: host_vars/iocage_06/iocage.yml
   :language: yaml+jinja
   :caption:

.. note::

   * The variables ``act_*`` are used to configure the template:

     * The user ``act_user`` will be created in the template.
     * The user ``act_user`` will serve as the Ansible ``remote_user``.
     * The file ``act_pk`` provides the public keys allowed to SSH to
       ``act_user`` in a jail.
     * The service ``sshd`` is enabled in ``act_rcconf``.

   * The connection plugin ``jailexec`` doesn't need SSH or public keys in
     the jails.

   * The template ``ansible-client`` uses DHCP. Set a fixed IP address if DHCP
     is not available.

.. important::

   * The user ``act_user`` must exist on the ``iocage``
     host. Otherwise, the module ``ansible.posix.authorized_key`` will
     fail. See ``playbooks/pb_iocage_template/pk.yml``.

   * The file ``files/pk_admins.txt`` has been sanitized. Adjust the
     public keys to your needs::

       shell> cat files/pk_admins.txt
       ssh-rsa <sanitized> admin@controller

files
^^^^^

.. literalinclude:: files/pkgs.json
   :language: json
   :caption:

.. note::

   The playbook :ref:`ug_pb-iocage-template` expects to find the file
   ``pkgs.json`` in the directory ``files``. See the tasks
   ``playbooks/pb_iocage_template/pkglist.yml`` and :ref:`ug_pb-iocage-template`.

Playbook output - Create templates
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini vbotka.freebsd.pb_iocage_template.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Templates
^^^^^^^^^

.. literalinclude:: out/out-02.txt
   :language: console
   :caption: [iocage_05]# iocage list -lt

.. literalinclude:: out/out-03.txt
   :language: console
   :caption: [iocage_06]# iocage list -lt

Playbook output - Create and start jails
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t clone -e clone=true \
                            vbotka.freebsd.pb_iocage_ansible_clients.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Playbook output - List jails
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini \
                            -t list \
                            -e debug=true \
                            vbotka.freebsd.pb_iocage_ansible_clients.yml

.. literalinclude:: out/out-05.txt
   :language: yaml+jinja
   :force:

Graph
^^^^^

.. code-block:: console

   (env) > ansible-inventory -i hosts --graph

.. literalinclude:: out/out-06.txt
   :language: console

Jails
^^^^^

.. literalinclude:: out/out-07.txt
   :language: console
   :caption: [iocage_05]# iocage list -l

.. literalinclude:: out/out-08.txt
   :language: console
   :caption: [iocage_06]# iocage list -l

Playbook pb-test.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test.yml
   :language: yaml+jinja

Playbook output - Display variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i hosts pb-test.yml

.. literalinclude:: out/out-09.txt
   :language: yaml+jinja
   :force:

.. hint::

   The command below stops and destroys the created jails::

     (env) > ansible-playbook -i iocage.ini \
                              -t clone_destroy \
                              -e clone_destroy=true \
                              -e iocage_module=false \
                              vbotka.freebsd.pb_iocage_ansible_clients.yml