.. _ug_filter_combine_properties:

.. index::
   single: filter vbotka.freebsd.combine_properties; Filter combine_properties
   single: vbotka.freebsd.combine_properties; Filter combine_properties
   single: combine_properties; Filter combine_properties
   single: project; Filter combine_properties
   single: swarms; Filter combine_properties
   single: property notes; Filter combine_properties

Filter vbotka.freebsd.combine_properties
----------------------------------------

.. contents::
   :local:
   :depth: 2

Synopsis
^^^^^^^^

The ``combine_properties`` filter merges default/global properties with
specification-specific jail manager properties for jails. It produces a
space-delimited ``key=value`` string ending with a consolidated ``notes="..."``
attribute containing user notes and configurable metadata.


Parameters
^^^^^^^^^^

.. list-table::
   :widths: 20 15 15 50
   :header-rows: 1

   * - Parameter
     - Type
     - Default
     - Comments
   * - **_input**
     - dictionary
     -
     - Base/global properties dictionary *(required)*.
   * - **host**
     - string
     -
     - Target inventory hostname (e.g., ``inventory_hostname``) used for the
       ``vmm=<host>`` note attribute *(required)*.
   * - **spec**
     - raw
     -
     - Specification mapping, a ``dict2items`` element (containing ``key`` and
       ``value``), or a plain string identifier *(required)*.
   * - **notes**
     - list / elements=string
     - ``['vmm', 'class']``
     - Ordered list of metadata keys to append to the ``notes="..."``
       attribute (e.g., ``vmm``, ``class``, ``swarm``, or custom attributes).

.. hint::

   View the documentation from the command line:

   .. code:: console

      (env) > ansible-doc -t filter vbotka.freebsd.combine_properties


Transformations
^^^^^^^^^^^^^^^

When evaluated (typically in a ``dict2items`` loop), the filter applies the
following rules:

* **Properties:** Keys in ``spec`` properties (``item.value.properties``) take
  precedence over and override matching keys in ``_input``.
* **Notes:** Any ``notes`` keys inside ``_input`` and ``item.value.properties``
  are removed from the main ``key=value`` assignments. Pre-existing notes from
  ``item.value.notes``, ``item.value.properties.notes``, and ``_input.notes``
  are concatenated first in that precedence order.
* **Attributes:** Requested metadata keys are evaluated and appended to
  ``notes="..."`` in the specified order:

  * ``vmm``: Evaluates to ``vmm=<host>``.
  * ``class``: Resolves from ``item.value.class`` as a string or
    comma-delimited list (e.g., ``class=log-client,nginx``).
  * ``swarm``: Resolves from ``item.value.swarm``, falling back to ``item.key``
    (or ``name`` / string identifier if not using ``dict2items``).
  * *Arbitrary keys:* Resolved directly from ``item.value[key]`` (list values
    are joined with commas; missing or empty keys are omitted).


Examples
^^^^^^^^

Playbook with Jails and Swarms
""""""""""""""""""""""""""""""

.. literalinclude:: ../examples/045/pb.yml
   :language: yaml+jinja

.. rubric:: Output

.. literalinclude:: ../examples/045/out/out-01.txt
   :language: yaml
   :force:

Multi-Host Mapping with Project Filter
""""""""""""""""""""""""""""""""""""""

.. literalinclude:: ../examples/045/pb-project.yml
   :language: yaml+jinja

.. rubric:: Output

.. literalinclude:: ../examples/045/out/out-02.txt
   :language: yaml
   :force:

Return Value
^^^^^^^^^^^^

.. list-table::
   :widths: 20 15 65
   :header-rows: 1

   * - Key
     - Type
     - Description
   * - **_value**
     - string
     - Space-delimited string of property assignments ending with ``notes="..."``.


.. seealso::

   * Example :ref:`example_045`
   * Ansible Galaxy `filter combine_properties`_
