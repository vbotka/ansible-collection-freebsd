# freebsd_pf

[![Build Status](https://app.travis-ci.com/vbotka/ansible-freebsd-pf.svg?branch=master)](https://app.travis-ci.com/vbotka/ansible-freebsd-pf)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-freebsd-pf)](https://github.com/vbotka/ansible-freebsd-pf/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.pf](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/pf/).

[Ansible role](https://galaxy.ansible.com/vbotka/freebsd_pf/). FreeBSD. Configure the PF firewall.

> [!WARNING]
> Because this role manipulates the firewall, there is a risk of locking yourself out. Make sure to read the handbooks first:
> * [FreeBSD Handbook PF](https://docs.freebsd.org/en/books/handbook/firewalls/#firewalls-pf)
> * [OpenBSD FAQ PF](https://www.openbsd.org/faq/pf/filter.html)

When experimenting with `pf` on a remote host, open an SSH session and, as `root`, run the command below before enabling `pf`:

```bash
shell> sleep 120; pfctl -d
```

This will disable `pf` after 2 minutes and let you open a new session to the remote host in case something goes wrong.


## Requirements and dependencies

### Collections

* `ansible.posix`
* `community.general`

### Optional dependencies

* [security/sshguard](https://www.freshports.org/security/sshguard/). See [sshguard fails to start](https://mail-index.netbsd.org/netbsd-users/2018/05/21/msg020789.html).
* [security/py-fail2ban](https://www.freshports.org/security/py-fail2ban/)
* [net/relayd](https://www.freshports.org/net/relayd/)


## Role Variables

* By default, this role:

  * installs enabled packages `pf_install=true` (see `tasks/packages.yml`)
  * configures and validates `/etc/pf.conf` (see `tasks/pfconf.yml`)
  * configures `pf_*` in `/etc/rc.conf` (see `tasks/rcconf-pf.yml`)
  * configures `pf_log_*` in `/etc/rc.conf` (see `tasks/rcconf-pflog.yml`)

* By default, the firewall and logging are disabled:

```yaml
pf_enable: false
pf_log_enable: false
```

* By default, [blacklistd](https://man.freebsd.org/cgi/man.cgi?query=blacklistd),
  [drop](https://bash.cyberciti.biz/firewall/bsd-spamhaus-lasso-spam-database-update-pf-firewall/),
  [fail2ban](https://www.fail2ban.org/),
  [relayd](https://www.freshports.org/net/relayd/), and
  [sshguard](https://www.sshguard.net/) are also disabled (see `defaults/main/pf.yml`):

```yaml
pf_blacklistd_enable: false
pf_drop_lasso_enable: false
pf_fail2ban_enable: false
pf_relayd_enable: false
pf_sshguard_enable: false
```

* Since version 2.7.1, the configuration of the above services is completely disabled by default (see the corresponding files in `defaults/main/`):

```yaml
pf_blacklistd: false
pf_drop_lasso: false
pf_fail2ban: false
pf_relayd: false
pf_sshguard: false
```

For example, if you want to configure and enable `blacklistd` and `relayd`, you have to set:

```yaml
pf_blacklistd: true
pf_blacklistd_enable: true
pf_relayd: true
pf_relayd_enable: true
```

See the corresponding files `defaults/main/*.yml` and adjust the variables to your needs.

* Review the defaults and examples in `vars/`.


## Workflow

1) Change the shell to `/bin/sh` if necessary:

```bash
shell> ansible srv.example.com -e 'ansible_shell_type=csh ansible_shell_executable=/bin/csh' -a 'sudo pw usermod freebsd -s /bin/sh'
```

2) Install the role and collections:

```bash
shell> ansible-galaxy role install vbotka.freebsd_pf
```

Install the collections if necessary:

```bash
shell> ansible-galaxy collection install ansible.posix
shell> ansible-galaxy collection install community.general
```

3) Create the firewall configuration.

Several `*-pf.conf.j2` templates are available. Pick a template that fits
your purpose (router, server, balancer, ...) and review the example variable
files `*.yml.sample` in `vars/`. The template `default-pf.conf.j2` and the
variables `pfconf_example*_default.yml.sample` are tested; other templates and
samples will need more attention and testing.

Note: You can create nested lists (tables, options, normalization, queuing,
translation, filtering, ...) for the `default-pf.conf.j2` template. The lists
will be flattened.

4) Create a playbook (`freebsd-pf.yml`):

```yaml
- hosts: srv.example.com
  roles:
    - vbotka.freebsd_pf
```

5) Review the handlers to see how starting, restarting, and reloading `pf` are
   implemented. Display the variables:

```bash
shell> ansible-playbook -t pf_debug -e pf_debug=true freebsd-pf.yml
```

6) Install packages:

```bash
shell> ansible-playbook -t pf_packages -e pf_install=true freebsd-pf.yml
```

Then disable package installation (`pf_install=false`) to speed up subsequent
playbook runs.

7) Configure the firewall.

Starting or restarting the firewall breaks SSH connections (see the handlers
for details). As a consequence, the start and reload handlers do not work
properly and the SSH connection will stall. Therefore, first configure the
rules:

```bash
shell> ansible-playbook -e pf_enable=false freebsd-pf.yml
```

Before you enable the firewall, open an SSH session to the remote host and run
the command below:

```bash
shell> sleep 120; pfctl -d
```

If you lock yourself out of the remote host, the command above will disable the
firewall in 2 minutes. You might always want to run this command when
experimenting with the firewall. Now enable the firewall:

```bash
shell> ansible-playbook -e pf_enable=true freebsd-pf.yml
```


## Update the firewall

Open an SSH connection to the host in case something goes wrong. Update and
validate the configuration without reloading the rules:

```bash
shell> ansible-playbook -e pf_conf_only=true -e pf_conf_validate=true freebsd-pf.yml
```

Reload the rules after the configuration has been updated and validated:

```bash
shell> ansible srv.example.com -m service -a "name=pf state=reloaded"
```


## Troubleshooting

### pf.conf

As a first step, enable backups of the configuration files:

```yaml
pf_backup_conf: true
```

If `/etc/pf.conf` does not pass validation, the play fails:

```yaml
TASK [vbotka.freebsd_pf : Pfconf: Configure and validate rules using template default-pf.conf.j2] ***
fatal: [srv.example.com]: FAILED! => changed=false
  checksum: 765302b1f0de9f200b2cab396e0271fc04e6adcc
  exit_status: 1
  msg: failed to validate
  stderr: |-
    /home/freebsd/.ansible/tmp/ansible-tmp-1554558267.39-44232067735996/source:119: syntax error
```

The message above shows the location of the syntax error (`source:119`) in the
temporary file created by the `template` module. It is difficult to find the
error when this temporary file is not available for review.

Enable `pf_conf_only=true` and disable validation (`pf_conf_validate=false`) to
find the problem:

```bash
shell> ansible-playbook -e pf_conf_only=true -e pf_conf_validate=false freebsd-pf.yml
```

Locate the syntax error in `/etc/pf.conf`:

```bash
shell> pfctl -n -f /etc/pf.conf
```

Update, validate, and reload the rules after the configuration has been fixed:

```bash
shell> ansible srv.example.com -m service -a "name=pf state=reloaded"
```

### FreeBSD 15 and later (`Failed to open netlink`)

Starting with FreeBSD 15.0, `pfctl` uses Netlink and opens the `pf` Netlink
handle even during syntax-only validation (`pfctl -nf`). If the `pf` kernel
module (`pf.ko`) is not loaded yet on the target host, validation fails:

```yaml
TASK [vbotka.freebsd_pf : Pfconf: Configure and validate rules using template default-pf.conf.j2] ***
fatal: [srv.example.com]: FAILED! => changed=false
  checksum: 765302b1f0de9f200b2cab396e0271fc04e6adcc
  exit_status: 1
  msg: failed to validate
  stderr: |-
    pfctl: Failed to open netlink: No such file or directory
```

Load the `pf` kernel module on the target host before running the playbook:

```bash
shell> kldload pf
```

Loading `pf.ko` registers the Netlink family without enabling packet filtering.
Alternatively, if you only want to generate `/etc/pf.conf` without validating
it, set both `pf_conf_only=true` and `pf_conf_validate=false`.

### relayd.conf

In the same way, you can troubleshoot `/usr/local/etc/relayd.conf`:

```bash
shell> ansible-playbook -t pf_relayd -e pf_debug=true -e pf_relayd_conf_validate=false -e pf_relayd_conf_only=true freebsd-pf.yml
```

Locate the syntax error in `/usr/local/etc/relayd.conf`:

```bash
shell> relayd -n -f /usr/local/etc/relayd.conf
```

Update, validate, and reload the rules after the configuration has been fixed:

```bash
shell> ansible srv.example.com -m service -a "name=relayd state=reloaded"
```


## Security

To prevent an unvalidated configuration from being reloaded by the handler,
`/etc/pf.conf` will not be created and the play will terminate if both
`pf_conf_only=false` and `pf_conf_validate=false` are set:

```bash
shell> ansible-playbook -e pf_conf_only=false -e pf_conf_validate=false freebsd-pf.yml
fatal: [srv.example.com]: FAILED! => changed=false
  msg: Validation can be turned off if pf_conf_only=True. End of play.
```

The role fails in the same way if `-e pf_relayd_conf_only=false -e pf_relayd_conf_validate=false` is passed.


## References

* [Book of PF](https://nostarch.com/pf3)
* [Firewalling with OpenBSD's PF packet filter](https://rlworkman.net/howtos/OpenBSD_pf_guide.html)
* [A Beginner's Guide To Firewalling with pf](https://srobb.net/pf.html)
* [PF Testing Your Firewall - OpenBSD Journal](https://undeadly.org/cgi?action=article&sid=20060928081238)
* [Quick setup of jail on ZFS using ezjail with PF NAT](https://forums.freebsd.org/threads/howto-quick-setup-of-jail-on-zfs-using-ezjail-with-pf-nat.30063/)
* [FreeBSD and blacklistd](https://www.cryptomonkeys.com/2018/05/freebsd-blacklistd/)
* [Blacklistd on FreeBSD](https://www.vultr.com/docs/how-to-install-blacklistd-on-freebsd-11-1)
* [Enforcing Fail2ban bans with PF](https://dbdemon.com/pf_and_fail2ban/)
* [Fail2Ban with PF](https://www.purplehat.org/?page_id=566)
* [Fail2Ban pf.conf: fix multiport syntax](https://github.com/fail2ban/fail2ban/pull/1925)
* [DROP - Don't Route Or Peer Lists](https://www.spamhaus.org/blocklists/do-not-route-or-peer/)
* [Script To Update Spamhaus Lasso Spam Database for PF Firewall](https://bash.cyberciti.biz/firewall/bsd-spamhaus-lasso-spam-database-update-pf-firewall/)
* [PF and sshguard](https://forums.freebsd.org/threads/how-to-get-pf-and-sshguard-to-stop-this-guy.64933/)
* [sshguard - man](https://man.freebsd.org/cgi/man.cgi?query=sshguard)
* [sshguard-setup - man](https://man.freebsd.org/cgi/man.cgi?query=sshguard-setup)
* [sshguard - ArchLinux Wiki](https://wiki.archlinux.org/title/Sshguard)
* [sshguard - Gentoo Wiki](https://wiki.gentoo.org/wiki/Sshguard)


## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)


## Author Information

[Vladimir Botka](https://botka.info)
