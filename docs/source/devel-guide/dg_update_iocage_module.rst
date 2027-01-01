.. _dg_update_iocage_module:

Update iocage module
--------------------

#. Clone the Git repository: https://github.com/vbotka/ansible-iocage.git

#. Switch to the ``current`` branch (if not already checked out).

#. Make changes on the ``current`` branch or create a new branch.

#. Update the code, commit your changes, and push to your fork if testing via
   ``setup.yml``. (Pull requests are welcome.)

#. Calculate the SHA-512 checksum of ``iocage.py``. For example (on Linux, or
   use ``sha512 -q iocage.py`` on FreeBSD):

   .. code-block:: console

      (env) > sha512sum iocage.py

#. To incorporate your changes into the collection, update the following files:

   * The checksum in ``setup/vars/checksum.yml``
   * ``setup/vars/branch.yml`` (if using a branch other than ``current``)
   * ``setup/vars/patch.yml`` and ``setup/files/module-iocage.*.patch`` (if needed)
   * The ``plugins.modules.iocage`` entry in ``setup/vars/plugins.yml`` (to point to your fork)

#. Ensure ``iocage`` is enabled in ``setup/vars/plugins_install.yml``. Then,
   from the collection root directory, update ``plugins/modules/iocage.py``:

   .. code-block:: console

      (env) > cd setup
      (env) > ansible-playbook setup.yml -t plugins

.. note::

   The ``plugins`` tasks are not idempotent if a patch is present.

.. warning::

   Upgrading the collection overwrites local modifications, and no upgrade
   procedure preserves custom changes. Back up your changes before upgrading;
   you are responsible for restoring them afterward.
