# freebsd_iocage

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://www.freebsd.org/doc/en/articles/bsdl-gpl/article.html)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-freebsd-iocage)](https://github.com/vbotka/ansible-freebsd-iocage/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.iocage](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/iocage/).

[Ansible role.](https://galaxy.ansible.com/ui/standalone/roles/vbotka/freebsd_iocage/) FreeBSD. Install, configure, and run iocage.

By default, the role:

* installs *iocage*
* tests sanity
* enables the *iocage* service

Optionally, the role:

* activates *iocage*
* configures *sysctl* and *iocage* defaults
* configures *rc.conf* and starts/restarts/stops/disables the *iocage* service
* copies files or mounts a dataset in a jail
* creates the variables *iocage_list_jails*, *iocage_list_bases*, *iocage_list_basejails*, and *iocage_list_templates*
* runs lists of *iocage* commands
* cleans files in a stopped jail

Take a look at *tasks/\** to understand the functionality. Then, adjust the
variables to your needs and enable the functionality depending on your scenario.


## Requirements


### Collections

* [ansible.posix](https://github.com/ansible-collections/ansible.posix)
* [community.general](https://github.com/ansible-collections/community.general)


### Recommended roles

* [vbotka.freebsd_postinstall](https://galaxy.ansible.com/ui/standalone/roles/vbotka/freebsd_postinstall/)
  to configure *sysctl.conf*, *loader.conf*, *fstab*, ZFS, etc.

* [vbotka.freebsd_network](https://galaxy.ansible.com/ui/standalone/roles/vbotka/freebsd_network/)
  to configure the network.


### Packages

Controller:

* [jc](https://pypi.org/project/jc/) — Converts the output of popular command-line tools and
  file types to JSON. Required by
  [community.general.jc](https://docs.ansible.com/ansible/latest/collections/community/general/jc_filter.html).

Remote hosts:

* FreeBSD package or port *sysutils/iocage*. If missing, the package or port
  will be installed by this role.


## Variables

See the defaults and examples in *vars/*.

* By default, the activation of *iocage* is disabled. Adjust the ZFS pool to
  your needs:

```yaml
freebsd_iocage_pool: zroot
freebsd_iocage_mount: /zroot/iocage
```

and enable the activation of *iocage*:

```yaml
freebsd_iocage_activate: true
```

* By default, sanity doesn't test the activation of *iocage*. You might want to
  enable it if you've already activated *iocage*:

```yaml
freebsd_iocage_sanity_zfs_pool_active: true
```

* Optionally, update *defaults.json* if you've already activated *iocage*. For
  example:

```yaml
freebsd_iocage_defaults_update:
  allow_mount: 1
```

* By default, the *iocage* service is enabled, but not started because the
  command */usr/local/etc/rc.d/iocage start* is not idempotent. This means the
  role will always report *changed* when you enable *freebsd_iocage_start*:

```yaml
freebsd_iocage_enable: true
freebsd_iocage_start: true
```

* The other *iocage* service actions (restart and stop) are also not idempotent
  and are disabled by default:

```yaml
freebsd_iocage_restart: false
freebsd_iocage_stop: false
```

* By default, the sanity check tests that the *iocage* service actions are
  mutually exclusive. The first enabled action in the order (start, restart,
  stop) is taken if you bypass this test (see *tasks/rcconf.yml*):

```yaml
freebsd_iocage_sanity_service: true
```


## Workflow

1) Change the shell on the remote host to */bin/sh* if necessary:

```bash
shell> ansible host -e 'ansible_shell_type=csh' \
                    -e 'ansible_shell_executable=/bin/csh' \
                    -a 'sudo pw usermod admin -s /bin/sh'
```

2) Install the roles. The roles *vbotka.freebsd_postinstall* and
   *vbotka.freebsd_network* are optional.

```bash
shell> ansible-galaxy role install vbotka.freebsd_iocage
shell> ansible-galaxy role install vbotka.freebsd_postinstall
shell> ansible-galaxy role install vbotka.freebsd_network
```

Install or update the collections if necessary:

```bash
shell> ansible-galaxy collection install ansible.posix
shell> ansible-galaxy collection install community.general
```

3) Adjust the variables to your needs.


4) Create the playbook and inventory:

```bash
shell> cat iocage.yml
- hosts: host
  roles:
    - vbotka.freebsd_iocage
```

```bash
shell> cat hosts
[host]
<host-ip-or-fqdn>
[host:vars]
ansible_connection=ssh
ansible_user=admin
ansible_become=true
ansible_become_method=sudo
ansible_python_interpreter=/usr/local/bin/python3.11
ansible_perl_interpreter=/usr/local/bin/perl
```

5) Install and configure the iocage host.

Add `-e freebsd_iocage_debug=true` to see details in the commands below. Some
tasks (clean, stat) provide additional details when you set `-e
freebsd_iocage_debug2=true`.

Check the syntax of the play:

```bash
shell> ansible-playbook iocage.yml --syntax-check
```

Display variables:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_debug -e freebsd_iocage_debug=true
```

Dry-run the package installation:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_pkg -e freebsd_iocage_install=true -CD
```

Install packages:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_pkg -e freebsd_iocage_install=true
```

Optionally, activate iocage:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_activate -e freebsd_iocage_activate=true
```

Run sanity tests:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_sanity
```

Optionally, configure iocage defaults:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_conf
```

Dry-run the play and display the potential differences:

```bash
shell> ansible-playbook iocage.yml -CD
```

Run the playbook. The role is idempotent. If you're sure the configuration is
correct, you can run the complete play:

```bash
shell> ansible-playbook iocage.yml
```


### Activation and the iocage dataset

The command *iocage activate* doesn't create the *iocage* dataset. Run, for
example, the command *iocage list* to create the dataset:

```console
[root@host /home/admin]# iocage list
Creating iocage/iocage
Creating iocage/iocage/download
Creating iocage/iocage/images
Creating iocage/iocage/jails
Creating iocage/iocage/log
Creating iocage/iocage/releases
Creating iocage/iocage/templates
Default configuration missing, creating one
+-----+------+-------+---------+-----+
| JID | NAME | STATE | RELEASE | IP4 |
+=====+======+=======+=========+=====+
+-----+------+-------+---------+-----+
```

Then, you can test the activated pool *iocage*:

```console
shell> ansible-playbook iocage.yml -t freebsd_iocage_sanity \
                                   -e freebsd_iocage_sanity_zfs_pool_active=true
...
host: ok=17   changed=0    unreachable=0    failed=0    skipped=9    rescued=0    ignored=0
```


### Start iocage

By default, the *iocage* service is enabled, but not started because the command
*/usr/local/etc/rc.d/iocage start* is not idempotent. Keep this default and
start the service via extra vars:

```bash
shell> ansible-playbook iocage.yml -e freebsd_iocage_start=true
```

The role will fail if any service action (start, restart, or stop) is active and
the service is disabled. You can selectively enable and start the service:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_rcconf \
                                   -e freebsd_iocage_start=true \
                                   -e freebsd_iocage_enable=true
```


### Restart iocage

For example, enable *freebsd_iocage_restart* if you update *rc.conf*:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_rcconf \
                                   -e freebsd_iocage_restart=true
```

Or if you update *defaults.json*:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_rcconf,freebsd_iocage_conf \
                                   -e freebsd_iocage_restart=true
```


### Disable iocage

Stop the service first if you want to disable it:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_rcconf \
                                   -e freebsd_iocage_stop=true \
                                   -e freebsd_iocage_enable=false
```


## Runner

By default, the *runner* and *stat* tasks are disabled. If you want to use them,
set:

```yaml
freebsd_iocage_runner: true
freebsd_iocage_stat: true
```

See *vars/runner.yml.sample* for how to configure *runner*. For example:

```yaml
freebsd_iocage_runner_cmd:
  fetch_141R:
    - cmd: iocage fetch --release 14.1-RELEASE
      creates: "{{ freebsd_iocage_mount }}/releases/14.1-RELEASE"
  create_141R_121:
    - cmd: iocage create --release 14.1-RELEASE --name test_121
      creates: "{{ freebsd_iocage_mount }}/jails/test_121"
  net_121:
    - cmd: iocage set vnet=off test_121
    - cmd: iocage set ip4_addr="em0|10.1.0.121/24" test_121
```

Run selected commands:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_stat,freebsd_iocage_runner \
                                   -e freebsd_iocage_stat=true \
                                   -e freebsd_iocage_runner=true \
                                   -e freebsd_iocage_runner_exec='fetch_141R,create_141R_121,net_121'
```

List jails on the remote host:

```bash
shell> iocage list -l
+------+----------+------+-------+------+--------------+-------------------+-----+----------+----------+
| JID  |   NAME   | BOOT | STATE | TYPE |   RELEASE    |        IP4        | IP6 | TEMPLATE | BASEJAIL |
+======+==========+======+=======+======+==============+===================+=====+==========+==========+
| None | test_121 | off  | down  | jail | 14.1-RELEASE | em0|10.1.0.121/24 | -   | -        | no       |
+------+----------+------+-------+------+--------------+-------------------+-----+----------+----------+
```


### Idempotent commands

The idempotency of the commands depends on the attributes *creates*, *removes*,
and *when*. For example, the commands *fetch_134R* and *create_134R_101* are
idempotent. The commands in the list *vnet_101* are not idempotent.

* Fetch 13.4-RELEASE if *releases/13.4-RELEASE* isn't already created.
* Create jail test_101 if *jails/test_101* isn't already created.
* Configure VNET in test_101.

```yaml
freebsd_iocage_runner_cmd:
  fetch_134R:
    - cmd: iocage fetch --release 13.4-RELEASE
      creates: "{{ freebsd_iocage_mount }}/releases/13.4-RELEASE"
  create_134R_101:
    - cmd: iocage create --release 13.4-RELEASE --name test_101
      creates: "{{ freebsd_iocage_mount }}/jails/test_101"
  vnet_101:
    - cmd: iocage set vnet=on test_101
    - cmd: iocage set defaultrouter=10.1.0.10 test_101
    - cmd: iocage set ip4_addr="vnet0|10.1.0.101/24" test_101
```

Run the *freebsd_iocage_stat* tasks to create the *iocage_list_\** variables if
you want to use them in the dictionary *freebsd_iocage_runner_cmd*. For example:

* Start jail test_101 if not already started:

```yaml
  start_101:
    - cmd: iocage start test_101
      when: "{{ iocage_list_jails.test_101.state != 'up' }}"
```

If the dictionary *iocage_list_jails* is needed, include the
*freebsd_iocage_stat* tasks. Then, this play is idempotent:

```bash
shell> ansible-playbook iocage.yml -t freebsd_iocage_stat,freebsd_iocage_runner \
                                   -e freebsd_iocage_stat=true \
                                   -e freebsd_iocage_runner=true \
                                   -e freebsd_iocage_runner_exec=start_101
```

Note that matching *creates* and *removes* options will be reported as *ok*,
while false evaluations of *when* will be *skipped*.

### failed_rc

Some commands return rc=1 when repeated. Use the attribute *failed_rc* to avoid
the command failing when running repeatedly. For example:

```yaml
freebsd_iocage_runner_cmd:
  sshd_start_101:
    - cmd: iocage exec test_101 /etc/rc.d/sshd start
      failed_rc: 2
```


## Data

By default, the *data* tasks are disabled. If you want to copy files or mount a
dataset in a jail, set:

```yaml
freebsd_iocage_data: true
```

This will either copy files into a jail directory or into a dataset that will be
mounted in a jail.

### ZFS dataset for mounting in a jail

If you want to create a dataset for mounting in a jail, set:

```yaml
freebsd_iocage_data_mount_enable: true
```

and declare the root for the datasets and the mountpoint. For example:

```yaml
freebsd_iocage_data_root: "{{ freebsd_iocage_pool }}/iocage-data"
freebsd_iocage_data_mount: "{{ freebsd_iocage_pool_mount }}/iocage-data"
```

Then, mount the datasets in already created jails using the *runner*
command. For example:

```yaml
freebsd_iocage_runner_cmd:
  data_101:
    - cmd: 'iocage fstab -a test_101 "{{ freebsd_iocage_data_mount }}/test_101 /mnt nullfs rw 0 0"'
      failed_rc: 2
  data_102:
    - cmd: 'iocage fstab -a test_102 "{{ freebsd_iocage_data_mount }}/test_102 /mnt nullfs rw 0 0"'
      failed_rc: 2
```

### Directory in a jail

If you want to copy files into a directory in an already created jail, set:

```yaml
freebsd_iocage_data_mount_enable: false
```

and declare the directory. For example:

```yaml
freebsd_iocage_data_dir: mnt
```

### Copy files to data

Populate the datasets with files you want to use in jails. For example:

```yaml
freebsd_iocage_data_jails:
  test_101:
    files:
      - name: firstboot.sh
        owner: root
        group: wheel
        mode: '0770'
  test_102:
    files:
      - name: firstboot.sh
        owner: root
        group: wheel
        mode: '0770'
```

For your convenience, a sample script is distributed at *files/firstboot.sh* in
the role. Adjust the script to your needs. Copy the files into a directory or a
dataset depending on *freebsd_iocage_data_mount_enable*. See *tasks/data.yml*:

```yaml
- name: "Data: Copy files to data."
  vars:
    dest_data_mount: "{{ freebsd_iocage_data_mount }}/{{ item.0.key }}"
    dest_jail_dir: "{{ freebsd_iocage_mount }}/jails/{{ item.0.key }}/{{ freebsd_iocage_data_dir }}"
    dest: "{{ freebsd_iocage_data_mount_enable | ternary(dest_data_mount, dest_jail_dir) }}"
  ansible.builtin.copy:
    ...
    dest: "{{ dest }}"
  loop: "{{ freebsd_iocage_data_jails | dict2items | subelements('value.files') }}"
```

Set the variables *freebsd_iocage_data_\** to your needs. See
*defaults/main/data.yml*.


## Ansible lint

Use the configuration file *.ansible-lint.local* when running
*ansible-lint*. Some rules might be disabled and some warnings might be
ignored. See the notes in the configuration file.

```bash
shell> ansible-lint -c .ansible-lint.local
```


## References

* [FreeBSD Handbook: Jails](https://docs.freebsd.org/en/books/handbook/jails/)
* [iocage - documentation](https://iocage.readthedocs.io/en/latest/)
* [GitHub: iocage](https://github.com/iocage/iocage)


## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://www.freebsd.org/doc/en/articles/bsdl-gpl/article.html)


## Author Information

[Vladimir Botka](https://botka.info)
