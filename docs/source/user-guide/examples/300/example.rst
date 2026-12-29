.. _example_300:

300 Module vbotka.freebsd.service
---------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: module vbotka.freebsd.service; Example 300
   single: vbotka.freebsd.service; Example 300
   single: service; Example 300
   single: filter community.general.jc; Example 300
   single: community.general.jc; Example 300
   single: pb-test.yml; Example 300

Use case
^^^^^^^^

Test the module :ref:`vbotka.freebsd.service <ug_module_service>`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── iocage.ini
  └── pb-test.yml

Synopsis
^^^^^^^^

* On ``iocage_05``, in the playbook ``pb-test.yml``, use the
  :ref:`vbotka.freebsd.service <ug_module_service>` module to query and display:

  * ``sshd`` ``rcvar``.
  * ``sshd`` ``status``.
  * ``sshd`` ``synopsis``.
  * Enabled services.
  * ``sshd`` ``rcvar`` parsed with ``community.general.jc('ini')``.

Requirements
^^^^^^^^^^^^

* :ref:`ug_module_service`
* Python ``jc`` package on the control node

Notes
^^^^^

* Privilege escalation (``ansible_become=true``) is not needed in
  ``iocage.ini`` for read-only `service(8)`_ queries (``rcvar``,
  ``status``, ``synopsis``, and ``enabled``).
* The filter `community.general.jc`_ requires the Python ``jc`` package on
  the Ansible control node.

.. seealso::

   * man `service(8)`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

Playbook pb-test.yml
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test.yml
   :language: yaml+jinja

Playbook output - Test module service
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-test.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:
