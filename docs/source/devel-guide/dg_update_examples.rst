.. _dg_update_examples:

Update examples
---------------

.. contents::
   :local:
   :depth: 1

Configure examples
^^^^^^^^^^^^^^^^^^

See ``docs/source/user-guide/examples/.configure.yml`` for example configuration
settings.

host_key_checking
^^^^^^^^^^^^^^^^^

If needed, disable `HOST_KEY_CHECKING`_ in ``ansible.cfg`` to avoid connection
errors when running the examples:

.. code-block:: ini
   :emphasize-lines: 5

   [defaults]
   callback_result_format = yaml
   display_skipped_hosts = false
   gathering = explicit
   host_key_checking = false
   interpreter_python = auto_silent
   log_path = /var/log/ansible.log

   [connection]
   pipelining = true

Contribute examples
^^^^^^^^^^^^^^^^^^^

To adapt the examples to your environment before regenerating outputs, update:

* ``iocage.ini`` files
* ``hosts`` or ``hosts/*.yml`` files
* ``files/*``

Update files
^^^^^^^^^^^^

From ``docs/``, list the ``files`` directories under
``source/user-guide/examples/``:

.. code-block:: console

   (env) > cd docs
   (env) > find source/user-guide/examples -type d -name files | xargs ls -1

   source/user-guide/examples/200/files:
   pk_admins.txt
   pk_admins.txt.orig
   pk_admins.txt.san
   pkgs.json

   ...

   source/user-guide/examples/321/files:
   build.example.com-sk.crt

   source/user-guide/examples/422/files:
   info.php

.. note::

   The ``*.orig`` files contain unsanitized originals and are excluded from:

   * The collection (see ``galaxy.yml``)
   * Git tracking (see ``.gitignore``)

Environment
^^^^^^^^^^^

Inspect ``docs/source/user-guide/examples/batch.sh`` to see how the following
environment variables control batch execution:

* ``VBOTKA_FREEBSD_BATCH``
* ``VBOTKA_FREEBSD_COPY_ORIG``
* ``VBOTKA_FREEBSD_DESTROY_JAILS``
* ``VBOTKA_FREEBSD_DESTROY_TEMPLATES``
* ``VBOTKA_FREEBSD_RUN_BATCH``

Run batch script
^^^^^^^^^^^^^^^^

From ``docs/source/user-guide/examples/``, run ``batch.sh`` to update the
examples:

.. code-block:: console

   (env) > cd docs/source/user-guide/examples
   (env) > ./batch.sh
