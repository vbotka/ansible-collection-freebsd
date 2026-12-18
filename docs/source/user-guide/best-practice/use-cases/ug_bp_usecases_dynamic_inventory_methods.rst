.. _ug_bp_usecases_dynamic_inventory_methods:

.. index::
   single: dynamic inventory methods; Best practice - use cases
   single: custom facts; Dynamic inventory methods
   single: inventory vbotka.freebsd.iocage2; Dynamic inventory methods
   single: filter vbotka.freebsd.clean_unsafe; Dynamic inventory methods

Dynamic inventory methods
^^^^^^^^^^^^^^^^^^^^^^^^^

This chapter outlines four methods for gathering ``iocage`` jail inventories
on FreeBSD hosts within an Ansible playbook:

1. The :ref:`vbotka.freebsd.iocage <ug_module_iocage>` module queries the host
   and creates the ``iocage_jails`` dictionary.

2. The `iocage(8)`_ command-line utility lists the jails, and the
   :ref:`vbotka.freebsd.iocage <ug_filter_iocage>` filter parses the output
   into a dictionary.

3. The `ansible.builtin.setup`_ module collects data produced by an executable
   `custom facts`_ script in ``/etc/ansible/facts.d/``, and the
   :ref:`vbotka.freebsd.iocage <ug_filter_iocage>` filter parses it into a
   dictionary.

4. The :ref:`vbotka.freebsd.iocage2 <ug_inventory_iocage2>` inventory plugin
   queries the host via ``ansible-inventory``, and the
   :ref:`vbotka.freebsd.clean_unsafe <ug_filter_clean_unsafe>` filter unwraps
   ``__ansible_unsafe`` values into a clean ``iocage_jails`` dictionary.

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

The following playbook demonstrates the first three approaches against the
``iocage`` host group:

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

Query iocage2 Inventory Plugin
""""""""""""""""""""""""""""""

Method 4 queries the :ref:`vbotka.freebsd.iocage2 <ug_inventory_iocage2>`
inventory plugin locally with ``ansible-inventory`` instead of running
``iocage`` commands directly in a task. Because ``ansible-inventory --list
--export`` serializes untrusted inventory values as ``{"__ansible_unsafe": ...}``
dictionaries, the output is piped through
:ref:`vbotka.freebsd.clean_unsafe <ug_filter_clean_unsafe>` to restore clean
native Python types.

.. note::

   The ``register`` projection syntax used in ``pb-01.yml`` requires
   ``ansible-core`` 2.19 or newer.

Configure the ``iocage2`` inventory source in ``hosts/06_iocage2.yml`` and the
managed host inventory in ``iocage.ini``:

.. code-block:: yaml
   :caption: hosts/06_iocage2.yml

   plugin: vbotka.freebsd.iocage2
   host: iocage_06
   user: admin
   get_properties: true
   inventory_hostname_tag: alias
   hooks_results:
     - /var/db/dhclient-hook.address.epair0b

.. code-block:: ini
   :caption: iocage.ini

   [iocage]
   iocage_06

   [iocage:vars]
   ansible_user=admin
   ansible_become=true
   ansible_python_interpreter=auto_silent

Create the playbook ``pb-01.yml``:

.. code-block:: yaml+jinja
   :caption: pb-01.yml

   - name: Create jails dictionary.
     hosts: iocage

     tasks:

       - name: Query iocage2 inventory plugin.
         delegate_to: localhost
         register:
           iocage_jails: (_task.result.stdout
                          | from_yaml
                          | vbotka.freebsd.clean_unsafe)._meta.hostvars
         changed_when: false
         ansible.builtin.command:
           cmd: "ansible-inventory -i hosts --list --export"

       - name: Display iocage_jails
         ansible.builtin.debug:
           var: iocage_jails.keys()

       - name: Display iocage_jails
         when: debug | d(false) | bool
         ansible.builtin.debug:
           var: iocage_jails.repos

Running the playbook with ``-e debug=true`` displays both the jail keys and
the cleaned ``iocage_jails.repos`` dictionary:

.. code-block:: console

   (penv) > ansible-playbook -i iocage.ini -e debug=true pb-01.yml

.. code-block:: text

   PLAY [Create jails dictionary.] ************************************************

   TASK [Query iocage2 inventory plugin.] *****************************************
   ok: [iocage_06 -> localhost]

   TASK [Display iocage_jails] ****************************************************
   ok: [iocage_06] =>
       iocage_jails.keys():
       - repos
       - repos_devel

   TASK [Display iocage_jails] ****************************************************
   ok: [iocage_06] =>
       iocage_jails.repos:
           iocage_basejail: 'no'
           iocage_boot: 'on'
           iocage_hooks:
           - '-'
           iocage_ip4: 172.16.99.21
           iocage_ip4_dict:
               ip4:
               -   ifc: vnet0
                   ip: 172.16.99.21
                   mask: '24'
               msg: ''
           iocage_ip6: '-'
           iocage_jid: '1'
           iocage_properties:
               boot: '1'
               cloned_release: 15.1-RELEASE
               defaultrouter: 172.16.99.1
               host_hostname: repos
               host_hostuuid: repos
               ip4: disable
               ip4_addr: vnet0|172.16.99.21/24
               ip6: disable
               ip6_addr: none
               jail_zfs_dataset: iocage/jails/repos/data
               last_started: '2026-12-09 00:09:01'
               notes: vmm=iocage_06 class=repos
               release: 15.1-RELEASE-p1
               source_template: ansible-repos
               state: up
               type: jail
               vnet: '1'
               vnet0_mac: f6289db7c30a f6289db7c30b
           iocage_release: 15.1-RELEASE-p1
           iocage_state: up
           iocage_template: ansible-repos
           iocage_type: jail

   PLAY RECAP *********************************************************************
   iocage_06                  : ok=3    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0

.. seealso::

   * Example :ref:`example_021`
   * Example :ref:`example_030`
