================================
vbotka.freebsd 1.2 Release Notes
================================

.. contents:: Topics


1.2.0
=====

Release Summary
---------------
FreeBSD 15.2 upgrade.

Major Changes
-------------
* Role apache upgraded to 2.10.1
* Role certificate upgraded to 2.10.1
* Role config_light upgraded to 2.10.1
* Role custom_image upgraded to 2.10.1
* Role dhcp upgraded to 2.10.0
* Role iocage upgraded to 1.5.0
* Role iocage_template upgraded to 1.5.0
* Role lib upgraded to 2.10.0
* Role network upgraded to 2.10.0
* Role nginx upgraded to 1.1.0
* Role packages upgraded to 2.10.0
* Role pf upgraded to 2.10.0
* Role poudriere upgraded to 2.10.1
* Role rsnapshot upgraded to 2.10.0
* Role zfs upgraded to 2.10.1

Minor Changes
--------------
* In filters, import AnsibleTypeError instead of deprecated
  AnsibleFilterTypeError.
* Unescaped regex '(\w+)=([\w\-,]+)' replaced in hosts configuration.
* Docs. UG update examples.
* Docs. AG and DG update.

Bugfixes
--------
* Fix playbook pb_iocage_ansible_clients.
* Docs. UG fix links.

Breaking Changes
----------------
* requires_ansible: '>=2.19.0'

Porting Guide
-------------

* Manual configuration of a new FreeBSD 15.2 remote host (rhost) for development:
  Create user admin and copy PK to /home/admin/.ssh/authorized_keys
  Install sudo: pkg install -y sudo
  Enable password-less sudo: echo "admin ALL=(ALL) NOPASSWD: ALL" >> /usr/local/etc/sudoers
  Test connection to the remote host: ssh admin@rhost sudo whoami
  Install git: pkg install -y git
  Clone main ports branch: git clone --depth 1 https://git.FreeBSD.org/ports.git /usr/ports

* Module pf
  In FreeBSD 15, pfctl was converted to communicate with the kernel over Netlink
  (pfctl_open()) and now opens the pf Netlink handle unconditionally—even during
  syntax-only validation (pfctl -nf <file>).

  When the pf role runs tasks/pfconf.yml with template validation enabled, it
  invokes pfctl before pf is started. If the pf kernel module (pf.ko) is not
  currently loaded on rhost, the pf Netlink family is not registered in the
  kernel, and pfctl fails with:
  pfctl: Failed to open netlink: No such file or directory

  Solution:
  Configure the postinstall role to load the module:

  fp_loader_conf_modules:
    - {name: pf, value: "YES" }

  Run the role:
  shell> ansible-playbook freebsd-postinstall.yml -t fp_loader
  Either reboot the system, or load the module manually: kldload pf
