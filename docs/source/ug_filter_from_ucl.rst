.. _ug_filter_from_ucl:

.. index::
   single: filter vbotka.freebsd.from_ucl; Filter from_ucl
   single: from_ucl; Filter from_ucl
   single: UCL (Universal Configuration Language); Filter from_ucl
   single: ucl; Filter from_ucl
   single: libucl; Filter from_ucl

Filter vbotka.freebsd.from_ucl
------------------------------

The ``from_ucl`` filter parses a `UCL`_ string into a Python data structure
(such as a dictionary or a list).

.. note::

   This filter requires the `ucl package`_ Python bindings for ``libucl`` to be
   installed on the Ansible controller.

.. hint::

   View the documentation from the command line:

   .. code:: console

      (env) > ansible-doc -t filter vbotka.freebsd.from_ucl

.. seealso::

   * Ansible Galaxy `filter from_ucl`_
