.. _example_322:

322 Create local package repository
-----------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: pkg repo; Example 322
   single: pkg_fetch; Example 322
   single: pkg_repos_conf; Example 322
   single: role vbotka.freebsd.packages; Example 322
   single: vbotka.freebsd.packages; Example 322
   single: role vbotka.freebsd.nginx; Example 322
   single: vbotka.freebsd.nginx; Example 322
   single: Nginx; Example 322
   single: filter vbotka.freebsd.to_ucl; Example 322
   single: vbotka.freebsd.to_ucl; Example 322
   single: to_ucl; Example 322
   single: pb-packages.yml; Example 322
   single: pb-nginx.yml; Example 322

Use case
^^^^^^^^

Fetch packages and create a local package repository. Configure a web server to
publish the repository.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── group_vars
  │   └── all
  │       ├── fetch.yml
  │       ├── nginx.yml
  │       ├── project-hosts.yml
  │       └── repos.yml
  ├── iocage.ini
  ├── pb-nginx.yml
  └── pb-packages.yml

Synopsis
^^^^^^^^

* On the managed nodes:

  * In the playbook ``pb-packages.yml``, use the role `vbotka.freebsd.packages`_
    (tags ``pkg_fetch`` and ``pkg_conf``) to fetch packages, create the package
    repository under ``/usr/local/www/pkg``, and configure ``pkg`` repositories.

  * In the playbook ``pb-nginx.yml``, use the role `vbotka.freebsd.nginx`_ to
    install and configure `Nginx`_ with directory indexing enabled to publish
    ``/usr/local/www/pkg``.

Requirements
^^^^^^^^^^^^

* `Role vbotka.freebsd.packages`_
* `Role vbotka.freebsd.nginx`_
* :ref:`ug_filter_to_ucl`
* Python `ucl package`_ on the control node
* Root privileges on the managed nodes

Notes
^^^^^

* In ``pb-packages.yml``, ``-t pkg_fetch,pkg_conf`` fetches the packages in
  ``pkg_fetch_list`` (``group_vars/all/fetch.yml``), creates the repository
  metadata in ``/usr/local/www/pkg`` (``pkg_fetch_create_repo: true``), and uses
  :ref:`vbotka.freebsd.to_ucl <ug_filter_to_ucl>` to write the repository files
  under ``/usr/local/etc/pkg/repos/``.

* ``group_vars/all/repos.yml`` configures the ``local`` repository URL as
  ``http://pkg.example.com/${ABI}``, while ``group_vars/all/nginx.yml`` includes
  ``localhost`` in ``server_name`` so the published directory can be tested via
  ``http://localhost``.

.. seealso::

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

group_vars
^^^^^^^^^^

.. literalinclude:: group_vars/all/project-hosts.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/repos.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/fetch.yml
   :language: yaml+jinja
   :caption:

.. literalinclude:: group_vars/all/nginx.yml
   :language: yaml+jinja
   :caption:

Playbook pb-packages.yml
^^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-packages.yml
   :language: yaml+jinja

Playbook output - Create repo and fetch packages
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini -t pkg_fetch,pkg_conf pb-packages.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook pb-nginx.yml
^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-nginx.yml
   :language: yaml+jinja

Playbook output - Configure Nginx
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-nginx.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

List repo
^^^^^^^^^

.. code-block:: console

   shell> ssh admin@iocage_05 fetch -qo - http://localhost

.. literalinclude:: out/out-04.txt
   :language: html

.. code-block:: console

   shell> ssh admin@iocage_06 fetch -qo - http://localhost

.. literalinclude:: out/out-06.txt
   :language: html
