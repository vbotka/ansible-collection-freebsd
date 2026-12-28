.. _example_321:

321 Configure package repository for Poudriere
----------------------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: Poudriere; Example 321
   single: pkg repo; Example 321
   single: pkg_keys; Example 321
   single: pkg_repos_conf; Example 321
   single: pkg_repos_conf_enable; Example 321
   single: signature_type; Example 321
   single: pubkey; Example 321
   single: mirror_type; Example 321
   single: role vbotka.freebsd.packages; Example 321
   single: vbotka.freebsd.packages; Example 321
   single: filter vbotka.freebsd.to_ucl; Example 321
   single: vbotka.freebsd.to_ucl; Example 321
   single: pb.yml; Example 321

Use case
^^^^^^^^

Use the role `vbotka.freebsd.packages`_ to configure a package repository for
`Poudriere`_.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── files
  │   └── build.example.com-sk.pub
  ├── host_vars
  │   └── iocage_06
  │       └── repos.yml
  ├── iocage.ini
  └── pb.yml

Synopsis
^^^^^^^^

* On ``iocage_06``, in the playbook ``pb.yml``, use the role
  `vbotka.freebsd.packages`_ (tags ``pkg_keys`` and ``pkg_conf``) to:

  * Copy the repository signing public key ``build.example.com-sk.pub`` to
    ``/usr/local/etc/pkg/keys/``.
  * Create the repository configuration
    ``/usr/local/etc/pkg/repos/build.conf``.

Requirements
^^^^^^^^^^^^

* `Role vbotka.freebsd.packages`_
* :ref:`ug_filter_to_ucl`
* Python `ucl package`_ on the control node
* Root privileges on the managed nodes

Notes
^^^^^

* Running ``pb.yml`` with ``-t pkg_keys,pkg_conf`` executes only the key
  deployment and repository configuration tasks of `vbotka.freebsd.packages`_.
* :ref:`vbotka.freebsd.to_ucl <ug_filter_to_ucl>` converts ``pkg_repos_conf``
  to `UCL`_ format in ``/usr/local/etc/pkg/repos/build.conf`` (for example,
  ``enabled: true`` becomes ``enabled = yes;``).
* The public key ``files/build.example.com-sk.pub`` is copied from the
  control node to ``/usr/local/etc/pkg/keys/`` on ``iocage_06``.

.. note::

   | `vbotka.freebsd.packages`_ is the role **packages** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_packages`_ is the role **freebsd_packages** in the namespace `vbotka`_.

.. seealso::

   * `Poudriere - Configure clients`_
   * man `pkg(8)`_
   * man `pkg.conf(5)`_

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

.. literalinclude:: host_vars/iocage_06/repos.yml
   :language: yaml+jinja
   :caption:

Playbook pb.yml
^^^^^^^^^^^^^^^

.. literalinclude:: pb.yml
   :language: yaml+jinja

Playbook output - Create repo
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -t pkg_keys,pkg_conf pb.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Repository build.conf
^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: out/out-02.txt
   :caption: /usr/local/etc/pkg/repos/build.conf
   :language: text

Configuration
^^^^^^^^^^^^^

.. code-block:: console

   [iocage_06]# pkg -vv

.. literalinclude:: out/out-03.txt
   :language: console

Update repos
^^^^^^^^^^^^

.. code-block:: console

   [iocage_06]# pkg update -f

.. literalinclude:: out/out-04.txt
   :language: console
