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

Minor Changes
--------------

Bugfixes
--------
* Docs. UG fix links.


Breaking Changes
----------------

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
  Either reboot the system, or load the module manualy: kldload pf

* Import ZFS pool
  Do not run zpool create on such a partition (or device). zpool create
  initializes a brand-new, empty pool and overwrites the existing ZFS metadata
  on the partition, destroying access to your data. To bring an existing ZFS
  pool online and keep all its data, you use zpool import.

  Step 1: Identify the old pool

  Run zpool import with no arguments to scan your disks and partitions:

    zpool import

  This outputs the old pool's name, numeric id, state, and backing partition
  (e.g., ada0p3, nda0p3, or gpt/zfs0).  (Note: If the old FreeBSD system used GELI
  full-disk encryption on that partition, you must attach it first with geli
  attach /dev/<partition> before zpool import can see the pool. If it used native
  ZFS encryption, zpool import will see the pool, and you will load keys afterward
  with zfs load-key.)

  Step 2: Import the pool (choose your scenario)

  Because an old zroot pool usually contains datasets with mountpoints like /,
  /usr, and /var, always use -R /mnt (alternate root) or -N (do not mount) on
  initial import so its datasets do not mount over your running system.

  Case A: Your current system does NOT already have a pool named zroot (For
  example, you booted from a FreeBSD installer/Live USB, or your current OS is
  installed on UFS.) If the old pool is already named zroot:

    zpool import -f -N -R /mnt zroot

  (Use -f if the pool was not cleanly exported with zpool export from the old system.)
  If the old pool had a different name (e.g., oldpool) and you want to rename it to zroot:

    zpool import -f -N -R /mnt oldpool zroot

  Verify and mount datasets safely:

  zpool status zroot
  zfs list -r -o name,mountpoint,canmount zroot
  zpool import -f -N -R /zroot zroot
