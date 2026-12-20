================================
vbotka.freebsd 1.1 Release Notes
================================

.. contents:: Topics


1.1.2
=====

Release Summary
---------------
Maintenance and documentation update.

Major Changes
-------------
* Filter clean_unsafe upgrade. Add unit test.
* Filter combine_properties upgrade.
* Filter iocage upgrade.
* Filter project upgrade.
* Filters from_ucl and to_ucl upgrade.
* Filters to_ast and ast_to_nginx upgrade.
* Inventory iocage update current.
* Lookup galaxy_info upgrade.
* Module iocage update current.
* Role haproxy upgraded to 1.1.1

Minor Changes
--------------
* Docs. UG add concept 'Runner'.
* Docs. UG update 'Filter vbotka.freebsd.ast_to_nginx'.
* Docs. UG update 'Filter vbotka.freebsd.clean_unsafe'.
* Docs. UG update 'Filter vbotka.freebsd.combine_properties'.
* Docs. UG update 'Filter vbotka.freebsd.from_ucl'.
* Docs. UG update 'Filter vbotka.freebsd.project'.
* Docs. UG update 'Filter vbotka.freebsd.to_ast'.
* Docs. UG update 'Filter vbotka.freebsd.to_ucl'.
* Docs. UG update 'Inventory vbotka.freebsd.iocage'.
* Docs. UG update 'Lookup vbotka.freebsd.galaxy_info'.
* Docs. UG update 'Introduction'.
* Docs. UG update BP use case 'Dynamic inventory methods'.
* Docs. UG update examples 010-019,040-043,045,330,436,437,527.
* Docs. Remove duplicate examples from sandbox.
* Update content in GitHub README.md

Bugfixes
--------

Breaking Changes / Porting Guide
--------------------------------
* Preview filter ast_to_haproxy removed. Use Jinja templates instead.


1.1.1
=====

Release Summary
---------------
Ansible 2.22 upgrade.

Major Changes
-------------

Minor Changes
--------------
* Role postinstall upgraded to 2.10.0
* Role iocage upgraded to 1.4.1
* Inventory plugin iocage2 upgrade. Tested in examples 020 and 021.
* Module cgetnet upgrade. Tested in example 302.
* Module service upgrade. Tested in example 300.
* Add playbook pb_iocage_sanity_duplicate_jail_names
* Docs. Add UG chapter pb_iocage_sanity_duplicate_jail_names
* Docs. Add UG chapter Dynamic inventory methods. Add sandbox 916.
* Docs. Add index 'duplicate inventory hosts'. Update example 523 and QA.
* Docs. UG update installation options.
* Docs. UG 'Best practice' chapters moved to the dict best-practice.
* Docs. UG update example 030, 932 and 933. Test custom facts.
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
