.. _ug_bp_usecases_dynamic_inventory_methods:

.. index::
   single: dynamic inventory methods; Best practice - use cases
   single: custom facts; Dynamic inventory methods

Dynamic inventory methods
^^^^^^^^^^^^^^^^^^^^^^^^^

This chapter outlines three methods for gathering ``iocage`` jail inventories
on FreeBSD hosts within an Ansible playbook:

1. The :ref:`vbotka.freebsd.iocage <ug_module_iocage>` module queries the host
   and creates the ``iocage_jails`` dictionary.

2. The `iocage`_ command-line utility lists the jails, and the
   :ref:`vbotka.freebsd.iocage <ug_filter_iocage>` filter parses the output
   into a dictionary.

3. The `ansible.builtin.setup`_ module collects data produced by an executable
   `custom facts`_ script in ``/etc/ansible/facts.d/``, and the
   :ref:`vbotka.freebsd.iocage <ug_filter_iocage>` filter parses it into a
   dictionary.

Custom Facts Script Implementation
""""""""""""""""""""""""""""""""""

To support Method 3, place the following Python script at
``/etc/ansible/facts.d/iocage.fact`` on the remote FreeBSD host and make it
executable (``chmod +x /etc/ansible/facts.d/iocage.fact``). It executes
``iocage list`` queries and outputs the results in JSON format:

.. code-block:: python

   #!/usr/bin/env python3
   """Output FreeBSD iocage list results as JSON for Ansible local facts."""

   from __future__ import annotations

   import json
   import os
   import subprocess

   IOCAGE_LIST_ARGS = {
       "jails": ["--long"],
       "plugins": ["--plugins"],
       "releases": ["--release", "--header"],
       "templates": ["--template", "--long"],
   }


   def main() -> None:
       env = {**os.environ, "CRYPTOGRAPHY_OPENSSL_NO_LEGACY": "1"}
       data: dict[str, str] = {}

       for key, args in IOCAGE_LIST_ARGS.items():
           result = subprocess.run(
               ["iocage", "list", *args],
               capture_output=True,
               text=True,
               encoding="utf-8",
               errors="replace",
               env=env,
           )
           data[key] = result.stdout

       print(json.dumps(data, indent=2))


   if __name__ == "__main__":
       main()

.. hint::

   See additional Ansible `custom facts`_ scripts in the ``files`` directory of
   `role vbotka.freebsd.iocage`_.

Demonstration Playbook
""""""""""""""""""""""

The following playbook demonstrates all three approaches against the ``iocage``
host group:

.. code-block:: yaml+jinja

   - name: Methods for acquiring iocage jails.
     hosts: iocage
     gather_facts: false

     vars:
       iocage_command: "{{ out.stdout | vbotka.freebsd.iocage('jails') }}"
       iocage_facts: "{{ ansible_local.iocage.jails | vbotka.freebsd.iocage('jails') }}"

     tasks:
       - name: 1. Get iocage jails using the iocage module.
         vbotka.freebsd.iocage:

       - ansible.builtin.debug:
           var: iocage_jails.keys()

       - name: 2. Get iocage jails using the command module.
         register: out
         changed_when: false
         ansible.builtin.command: iocage list -l

       - ansible.builtin.debug:
           var: iocage_command.keys()

       - name: 3. Access pre-installed custom facts.
         ansible.builtin.setup:
           filter: ansible_local

       - ansible.builtin.debug:
           var: iocage_facts.keys()

Playbook Output
"""""""""""""""

Running the playbook against hosts ``iocage_05`` and ``iocage_06`` yields
identical jail key lists across all three methods:

.. code-block:: text

   PLAY [Methods for acquiring iocage jails.] *************************************

   TASK [1. Get iocage jails using the iocage module.] ****************************
   ok: [iocage_05]
   ok: [iocage_06]

   TASK [ansible.builtin.debug] ***************************************************
   ok: [iocage_05] =>
       iocage_jails.keys():
       - repos
       - repos-devel
   ok: [iocage_06] =>
       iocage_jails.keys():
       - repos
       - repos-devel

   TASK [2. Get iocage jails using the command module.] ***************************
   ok: [iocage_05]
   ok: [iocage_06]

   TASK [ansible.builtin.debug] ***************************************************
   ok: [iocage_06] =>
       iocage_command.keys():
       - repos
       - repos-devel
   ok: [iocage_05] =>
       iocage_command.keys():
       - repos
       - repos-devel

   TASK [3. Access pre-installed custom facts.] ***********************************
   ok: [iocage_05]
   ok: [iocage_06]

   TASK [ansible.builtin.debug] ***************************************************
   ok: [iocage_05] =>
       iocage_facts.keys():
       - repos
       - repos-devel
   ok: [iocage_06] =>
       iocage_facts.keys():
       - repos
       - repos-devel

   PLAY RECAP *********************************************************************
   iocage_05                  : ok=6    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
   iocage_06                  : ok=6    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0

.. seealso::

   Example :ref:`example_030`.
