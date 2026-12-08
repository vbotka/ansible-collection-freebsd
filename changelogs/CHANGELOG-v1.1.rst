================================
vbotka.freebsd 1.1 Release Notes
================================

.. contents:: Topics


1.1.1
=====

Release Summary
---------------

Major Changes
-------------

Minor Changes
--------------
* Role postinstall upgraded to 2.10.0
* Inventory plugin iocage2 upgrade. Tested in sandbox 020 and 021.
* Module cgetnet upgrade. Tested in example 302. Add sandbox 302.
* Module service upgrade. Tested in example 300. Update sandbox 300.
* Role iocage upgraded to 1.4.1
* Add playbook pb_iocage_sanity_duplicate_jail_names
* Docs. Add UG chapter pb_iocage_sanity_duplicate_jail_names
* Docs. Add index 'duplicate inventory hosts'. Update example 523 and QA.
* Docs. Update UG installation options.
* Docs. Add UG chapter Dynamic inventory methods. Add sandbox 916.
* Docs. UG best practice chapters moved to the dict best-practice.
* Docs. UG update example and sandbox 030; add 932 and 933. Test custom fact
  iocage-\*.fact
* Docs. UG update examples 020 and 021. Tested inventory plugin iocage2 upgrade.
* Docs. UG update chapter 'Inventory vbotka.freebsd.iocage2'.
* Docs. UG update chapter 'Best practice'.

Bugfixes
--------
* Fix filter combine_properties documentation.


1.1.0
=====

Release Summary
---------------
Ansible 2.21.5 upgrade. Remote hosts tested with 14.5 and 15.1

Major Changes
-------------
* Add module cgetent.
* Add filters ast_to_haproxy, clean_unsafe, combine_properties, project, and
  to_ast.
* Upgrade role dhcp to 2.9.1
* Upgrade role haproxy to 1.0.1
* Upgrade role nginx to 1.0.2
* Upgrade role packages to 2.9.9
* Upgrade role pf to 2.9.3
* Upgrade role postinstall to 2.9.4

Minor Changes
--------------
* Docs. Update Guides.
* Docs. Add examples.
* Docs. Add Sphinx dark theme sphinx_rtd_dark_mode
* Docs. Add CSS custom_dark.css
* Docs. Update requirements.txt

Bugfixes
--------

Breaking Changes / Porting Guide
--------------------------------
* Filter dict_to_ast renamed to to_ast.
