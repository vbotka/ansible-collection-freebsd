.. _ug_filter_project:

.. index::
   single: filter vbotka.freebsd.project; Filter project
   single: project; Filter project
   single: vmm; Filter project
   single: class; Filter project

Filter vbotka.freebsd.project
-----------------------------

The ``project`` filter restructures a dictionary of jails defined with
``vmm`` (jail manager) and ``class`` attributes. It groups jail specifications
under their respective jail manager (``vmm``) and inverts the ``class``
attribute into a reverse-lookup dictionary mapping class names to lists of
jail names.

.. hint::

   View the documentation from the command line:

   .. code:: console

      (env) > ansible-doc -t filter vbotka.freebsd.project

.. seealso::

   * Concept :ref:`ug_concepts_project`
   * Example :ref:`example_041`
   * Ansible Galaxy `filter project`_
