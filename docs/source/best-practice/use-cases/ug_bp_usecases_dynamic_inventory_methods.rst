.. _ug_bp_usecases_dynamic_inventory_methods:

Dynamic inventory methods
^^^^^^^^^^^^^^^^^^^^^^^^^

.. index::
   single: dynamic inventory methods; Best practice
   single: custom facts; Dynamic inventory methods

This chapter outlines methods for gathering ``iocage`` jail
inventories on FreeBSD hosts within an Ansible playbook:

1. Module :ref:`vbotka.freebsd.iocage<ug_module_iocage>` queries host
   and creates the dictionary ``iocage_jails``.

2. Command-line utility `iocage`_ lists jails and the filter
   :ref:`vbotka.freebsd.iocage<ug_filter_iocage>` parses it into a
   dictionary.

3. Module `ansible.builtin.setup`_ reads data produced by a custom
   facts script inside ``/etc/ansible/facts.d/`` and parses it with
   the filter :ref:`vbotka.freebsd.iocage<ug_filter_iocage>`.

Custom Facts Script Implementation
----------------------------------

To support Method 3, place the following Python script at
``/etc/ansible/facts.d/iocage.fact`` on the remote FreeBSD host. It executes
various ``iocage list`` queries and outputs them in a structured JSON format.

.. code-block:: python

   #!/usr/local/bin/python

   import json
   import os
   from subprocess import Popen, PIPE

   data = {}

   my_env = os.environ.copy()
   my_env.update({'CRYPTOGRAPHY_OPENSSL_NO_LEGACY': '1'})

   cmds = {
       'jails': ['--long'],
       'plugins': ['--plugins'],
       'releases': ['--release', '--header'],
       'templates': ['--template', '--long']
   }

   cmd = ['iocage', 'list']

   for list_key, attrs in cmds.items():
       my_cmd = cmd + attrs
       p = Popen(my_cmd, stdout=PIPE, stderr=PIPE, env=my_env)
       stdout, stderr = p.communicate()
       data[list_key] = stdout.decode("utf-8")

   print(json.dumps(data, indent=2))

Demonstration Playbook
----------------------

The following playbook demonstrates all three approaches against the ``iocage``
host group:

.. code-block:: yaml+jinja

   - name: Methods for acquiring iocage jails.
     hosts: iocage

     vars:

       iocage_command: "{{ out.stdout | vbotka.freebsd.iocage('jails') }}"
       iocage_facts: "{{ ansible_local.iocage.jails | vbotka.freebsd.iocage('jails') }}"

     tasks:

       - name: 1. Get iocage datasets using the iocage module.
         vbotka.freebsd.iocage:

       - debug:
           var: iocage_jails.keys()

       - name: 2. Get iocage jails using the command module.
         register: out
         changed_when: false
         command: iocage list -l

       - debug:
           var: iocage_command.keys()

       - name: 3. Access pre-installed custom facts.
         setup:
           filter: ansible_local

       - debug:
           var: iocage_facts.keys()

Playbook Output
---------------

Running the playbook against hosts ``iocage_05`` and ``iocage_06`` yields
identical jail key lists across all three methods:

.. code-block:: yaml

   PLAY [Methods for acquiring iocage jail.] **************************************

   TASK [1. Get iocage jails using the iocage module.] ****************************
   ok: [iocage_05]
   ok: [iocage_06]

   TASK [debug] *******************************************************************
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

   TASK [debug] *******************************************************************
   ok: [iocage_06] => 
       iocage_command.keys():
       - repos
       - repos-devel
   ok: [iocage_05] => 
       iocage_command.keys():
       - repos
       - repos-devel

   TASK [3. Access custom facts.] *************************************************
   ok: [iocage_05]
   ok: [iocage_06]

   TASK [debug] *******************************************************************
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
