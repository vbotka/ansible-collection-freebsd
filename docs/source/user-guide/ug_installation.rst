    
.. _ug_installation:

Installation
************

Install the collection from Ansible Galaxy:

.. code-block:: console

   (env) > ansible-galaxy collection install vbotka.freebsd

Upgrade the collection if already installed. For example:

.. code-block:: console

   (env) > ansible-galaxy collection install --upgrade vbotka.freebsd

.. code-block:: console

   Starting galaxy collection install process
   Process install dependency map
   Starting collection install process
   'vbotka.freebsd:1.0.4' is already installed, skipping.
   'ansible.posix:2.2.2' is already installed, skipping.
   'ansible.utils:6.1.0' is already installed, skipping.
   'community.general:13.3.0' is already installed, skipping.
   'community.library_inventory_filtering_v1:1.1.5' is already installed, skipping.

Optionally, download the tarball from `Ansible Galaxy -> Install -> Download`_
and install the collection manually. For example:

.. code-block:: console

   (env) > ansible-galaxy collection install ~/Downloads/vbotka-freebsd-1.1.0.tar.gz

or, install the collection from GitHub:

.. code-block:: console

   (env) > ansible-galaxy collection install git+https://github.com/vbotka/ansible-collection-freebsd.git

.. tip::

   See :ref:`ag_setup` on how to install additional plugins and roles.


.. note::

   To install the latest version :ref:`dg_clone_git`.

.. seealso::

   `Installing collections`_.
