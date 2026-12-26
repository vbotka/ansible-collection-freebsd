# rsnapshot

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-rsnapshot)](https://github.com/vbotka/ansible-rsnapshot/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.rsnapshot](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/rsnapshot/).

[Ansible role](https://galaxy.ansible.com/vbotka/rsnapshot/) to install and configure [rsnapshot](https://rsnapshot.org/).


## Requirements

### Collections

- `community.general`

### Roles

- [ansible_lib](https://galaxy.ansible.com/vbotka/ansible_lib)


## Role Variables

See `defaults` and examples in `vars`.

By default, no backup points are defined by the variables
`rsnapshot_backup_points` and `rsnapshot_backup_points_test`. At least one
backup point must be defined; otherwise, `rsnapshot` will fail with the error:

```
ERROR: At least one backup point must be set. rsnapshot can not continue.
```

## Workflow

1. Install the role:

   ```bash
   ansible-galaxy install vbotka.rsnapshot
   ```

2. Create the playbook `rsnapshot.yml`:

   ```yaml
   - hosts: webserver
     roles:
       - vbotka.rsnapshot
   ```

3. Test the syntax:

   ```bash
   ansible-playbook rsnapshot.yml --syntax-check
   ```

4. Install packages:

   ```bash
   ansible-playbook rsnapshot.yml -t rsnapshot_pkg -e rsnapshot_install=true
   ```

5. Dry-run the play and display changes:

   ```bash
   ansible-playbook rsnapshot.yml --check --diff
   ```

6. Run the play:

   ```bash
   ansible-playbook rsnapshot.yml
   ```

## Automatic collection of configuration variables

The list `rsnapshot_conf_vars` holds all configuration keys of `rsnapshot.conf`
except `backup`. If you use the template:

```yaml
rsnapshot_config_template: rsnapshot-auto.conf.j2
```

the tasks in `tasks/vars-auto.yml`, selected from the dictionary:

```yaml
rsnapshot_config_template_vars:
  rsnapshot-auto.conf.j2: vars-auto.yml
  rsnapshot-auto-test.conf.j2: vars-auto.yml
```

collect all variables of the form `rsnapshot_<key>` matching the keys in
`rsnapshot_conf_vars`, and create the dictionary `rsnapshot_conf_dict`. For
example:

```yaml
rsnapshot_conf_dict:
  cmd_cp: /bin/cp
  cmd_logger: /usr/bin/logger
  cmd_rm: /bin/rm
  cmd_rsync: /usr/local/bin/rsync
  cmd_ssh: /usr/bin/ssh
  config_version: '1.2'
  link_dest: '1'
  lockfile: /var/run/rsnapshot.pid
  logfile: /var/log/rsnapshot
  loglevel: '3'
  no_create_root: '0'
  retain_daily: '7'
  retain_hourly: '6'
  retain_monthly: '3'
  retain_weekly: '4'
  snapshot_root: /export/backup/snapshots
  verbose: '2'
```

Default `rsnapshot_<key>` variables are provided by this role for the enabled
keys in the default configuration file (for example,
`/usr/local/etc/rsnapshot.conf.default` on FreeBSD). See:

- OS-independent variables `rsnapshot_<key>` in `defaults/main/conf.yml`
- OS-dependent variables `rsnapshot_<key>` in:

  - `vars/defaults/Debian.yml`
  - `vars/defaults/FreeBSD.yml`
  - `vars/defaults/RedHat.yml`

The template uses the dictionary `rsnapshot_conf_dict` together with the lists
`rsnapshot_backup_points` and `rsnapshot_exclude` to create the configuration
file `rsnapshot.conf`. For example, `/usr/local/etc/rsnapshot.conf`:

```
# Ansible managed
# rsnapshot-auto.conf.j2
# PLEASE BE AWARE OF THE FOLLOWING RULE:
# This file requires tabs between elements

cmd_cp              /bin/cp
cmd_logger          /usr/bin/logger
cmd_rm              /bin/rm
cmd_rsync           /usr/local/bin/rsync
cmd_ssh             /usr/bin/ssh
config_version      1.2
link_dest           1
lockfile            /var/run/rsnapshot.pid
logfile             /var/log/rsnapshot
loglevel            3
no_create_root      0
retain      daily   7
retain      hourly  6
retain      monthly 3
retain      weekly  4
snapshot_root       /export/backup/snapshots
verbose             2

### BACKUP POINTS/SCRIPTS
backup	/root/          localhost/
backup	/home/          localhost/
backup	/etc/           localhost/
backup	/usr/local/etc/ localhost/

### EXCLUDE
exclude	.git/
exclude	.#*
```

In the same way, `rsnapshot-test.conf` is created using the list
`rsnapshot_backup_points_test` and the test root `rsnapshot_snapshot_root_test`.

Feel free to create your own templates and `vars-*.yml` task files, and update
the dictionary `rsnapshot_config_template_vars`.


## Local customization

Put your local customization into `vars/main.yml`. This file is ignored by
version control and is preserved when updating the role.


## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)


## Author Information

[Vladimir Botka](https://botka.info)
