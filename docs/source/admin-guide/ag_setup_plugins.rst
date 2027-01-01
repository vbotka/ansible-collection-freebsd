.. _ag_setup_plugins:

Plugins
-------

.. contents::
   :local:
   :depth: 1

Tested plugins
^^^^^^^^^^^^^^

The ``plugins`` dictionary in ``setup/vars/plugins.yml`` lists the tested
plugins available for installation:

.. code-block:: yaml

   plugins_no: 4
   plugins:
     connection:
       jailexec: https://raw.githubusercontent.com/chofstede/ansible_jailexec
     inventory:
       iocage: preinstalled in distfiles
     modules:
       iocage: https://raw.githubusercontent.com/vbotka/ansible-iocage
       ucl: https://raw.githubusercontent.com/vbotka/ansible-ucl

Specify the plugins you want to install in the ``plugins_install`` dictionary
in ``setup/vars/plugins_install.yml``. Then, from the collection root
directory, run the playbook:

.. code-block:: console

   (env) > cd setup
   (env) > ansible-playbook setup.yml -t plugins

Other plugins
^^^^^^^^^^^^^

To install other plugins into this collection, update the ``plugins`` and
``plugins_install`` dictionaries (and ``plugins_no``, if required). In
addition, update the following:

* ``setup/vars/branch.yml``
* ``setup/vars/checksum.yml``
* ``setup/vars/patch.yml`` and files in ``setup/files/`` (if necessary)

.. seealso::

   * :ref:`dg_update_iocage_module`

.. warning::

   Upgrading the collection overwrites local changes and installed plugins, and
   no upgrade procedure preserves custom modifications. Back up your changes
   before upgrading; you are responsible for restoring them afterward.
