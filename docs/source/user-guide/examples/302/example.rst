.. _example_302:

302 Module vbotka.freebsd.cgetent
---------------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: module vbotka.freebsd.cgetent; Example 302
   single: vbotka.freebsd.cgetent; Example 302
   single: cgetent; Example 302
   single: /usr/share/misc/termcap; Example 302
   single: /etc/login.conf; Example 302
   single: pb-test-01.yml; Example 302

Use case
^^^^^^^^

Test the module :ref:`vbotka.freebsd.cgetent <ug_module_cgetent>`.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── iocage.ini
  └── pb-test-01.yml

Synopsis
^^^^^^^^

* On ``iocage_05``, in the playbook ``pb-test-01.yml``, use
  :ref:`vbotka.freebsd.cgetent <ug_module_cgetent>` to query and display the
  ``default`` entry from:

  * ``/usr/share/misc/termcap``
  * ``/etc/login.conf``

Requirements
^^^^^^^^^^^^

* :ref:`ug_module_cgetent`

Notes
^^^^^

* :ref:`vbotka.freebsd.cgetent <ug_module_cgetent>` reads FreeBSD
  capability databases (`getcap(3)`_ format) and returns the parsed key-value
  pairs in the ``cgetent`` return dictionary (``out.cgetent``).
* Privilege escalation (``ansible_become=true``) is not needed in
  ``iocage.ini`` to query world-readable capability databases such as
  ``/usr/share/misc/termcap`` and ``/etc/login.conf``.

.. seealso::

   * `getcap(3)`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

Inventory iocage.ini
^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: iocage.ini
   :language: ini

Playbook pb-test-01.yml
^^^^^^^^^^^^^^^^^^^^^^^

.. literalinclude:: pb-test-01.yml
   :language: yaml+jinja

Playbook output - Test module cgetent
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -i iocage.ini pb-test-01.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:
