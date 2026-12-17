.. _ug_filter_clean_unsafe:

.. index::
   single: filter vbotka.freebsd.clean_unsafe; Filter clean_unsafe
   single: clean_unsafe; Filter clean_unsafe

Filter vbotka.freebsd.clean_unsafe
----------------------------------

.. contents::
   :local:
   :depth: 2

Synopsis
^^^^^^^^

The ``clean_unsafe`` filter recursively traverses nested data structures
(mappings, sequences, and sets), unwraps ``__ansible_unsafe`` dictionaries, and
converts Ansible unsafe or tagged wrapper objects back to native Python types.

To mitigate template-injection vulnerabilities, Ansible marks values originating
from untrusted or external sources (such as inventory plugins) as unsafe or
untrusted. When serialized to JSON by commands such as
``ansible-inventory --list --export``, these values are encoded as single-key
``{"__ansible_unsafe": ...}`` dictionaries. Parsing that output with
``from_json`` (which defaults to the ``tagless`` profile in ``ansible-core``
2.19+) or ``from_yaml`` preserves those ``__ansible_unsafe`` wrapper
dictionaries as literal keys in the resulting variables.

The ``clean_unsafe`` filter strips those wrappers and restores native Python
types (``dict``, ``list``, ``tuple``, ``set``, ``frozenset``, ``str``,
``bytes``, ``int``, and ``float``), making the data suitable for clean YAML/JSON
serialization and downstream filtering.

.. warning::

   Stripping unsafe or untrusted wrappers removes Ansible's safeguard against
   unintended Jinja2 template evaluation on those values. Use this filter only
   for serialization, display, or on trusted data.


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
     - raw
     -
     - Data structure (mapping, sequence, set, or scalar) containing
       ``__ansible_unsafe`` wrapper dictionaries or Ansible unsafe/tagged types.

.. hint::

   View the documentation from the command line:

   .. code-block:: console

      (env) > ansible-doc -t filter vbotka.freebsd.clean_unsafe


Examples
^^^^^^^^

Input
"""""

Excerpt of ``inventory._meta.hostvars`` parsed from
``ansible-inventory --list --export``:

.. code-block:: yaml

   inventory:
     _meta:
       hostvars:
         log-server-01:
           iocage_basejail:
             __ansible_unsafe: 'no'
           iocage_boot:
             __ansible_unsafe: 'on'
           iocage_hooks:
             - __ansible_unsafe: '-'
           iocage_ip4:
             __ansible_unsafe: 172.16.99.10
           iocage_ip4_dict:
             ip4:
               - ifc:
                   __ansible_unsafe: vnet0
                 ip:
                   __ansible_unsafe: 172.16.99.10
                 mask:
                   __ansible_unsafe: '24'
             msg:
               __ansible_unsafe: ''
           iocage_jid:
             __ansible_unsafe: '1'
           iocage_state:
             __ansible_unsafe: up

Tasks
"""""

.. note::

   The ``register`` projection syntax below requires ``ansible-core`` 2.19 or
   newer.

.. code-block:: yaml

   - name: Query iocage inventory
     delegate_to: localhost
     changed_when: false
     register:
       inventory: _task.result.stdout | ansible.builtin.from_json
     ansible.builtin.command:
       cmd: "ansible-inventory -i hosts --list --export"

   - name: Sanitize and display cleaned hostvars
     ansible.builtin.debug:
       msg: "{{ inventory._meta.hostvars | vbotka.freebsd.clean_unsafe | ansible.builtin.to_nice_yaml }}"

Output
""""""

.. code-block:: yaml

   log-server-01:
     iocage_basejail: 'no'
     iocage_boot: 'on'
     iocage_hooks:
       - '-'
     iocage_ip4: 172.16.99.10
     iocage_ip4_dict:
       ip4:
         - ifc: vnet0
           ip: 172.16.99.10
           mask: '24'
       msg: ''
     iocage_jid: '1'
     iocage_state: up


Return Value
^^^^^^^^^^^^

.. list-table::
   :widths: 20 15 65
   :header-rows: 1

   * - Key
     - Type
     - Description
   * - **_value**
     - raw
     - The sanitized data structure with all ``__ansible_unsafe`` wrappers
       removed and Ansible unsafe or tagged types converted to native Python
       objects.

.. seealso::

   * `Ansible issue #82999: ansible-inventory --list JSON output shows unsafe values as dictionaries with __ansible_unsafe key <https://github.com/ansible/ansible/issues/82999>`_
   * Ansible Galaxy `filter clean_unsafe`_
