.. index::
   single: filter vbotka.freebsd.to_ucl; Filter to_ucl
   single: to_ucl; Filter to_ucl
   single: UCL (Universal Configuration Language); Filter to_ucl
   single: ucl; Filter to_ucl
   single: libucl; Filter to_ucl
   single: msgpack; Filter to_ucl

.. _ug_filter_to_ucl:

Filter vbotka.freebsd.to_ucl
----------------------------

The ``to_ucl`` filter converts a YAML dictionary to a `UCL`_ string.

.. note::

   Requirements on the Ansible controller:

   * `ucl package`_ (Python bindings for ``libucl``)
   * `msgpack package`_ (optional; required only when ``input_format=msgpack``)

.. hint::

   View the documentation from the command line:

   .. code-block:: console

      (env) > ansible-doc -t filter vbotka.freebsd.to_ucl

.. seealso::

   * Ansible Galaxy `filter to_ucl`_
