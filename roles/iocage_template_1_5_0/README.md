# freebsd_iocage_template

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-freebsd-iocage-template)](https://github.com/vbotka/ansible-freebsd-iocage-template/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.iocage_template](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/iocage_template).

[Ansible role](https://galaxy.ansible.com/ui/standalone/roles/vbotka/freebsd_iocage_template/) to create and configure iocage templates on FreeBSD.

## Requirements

Works out of the box in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/).

### Collections

- [ansible.posix](https://github.com/ansible-collections/ansible.posix)
- [community.general](https://github.com/ansible-collections/community.general)

### Recommended roles

- [vbotka.freebsd_iocage](https://galaxy.ansible.com/ui/standalone/roles/vbotka/freebsd_iocage/) to install, configure, and activate `iocage` on the host.
- [vbotka.freebsd_postinstall](https://galaxy.ansible.com/ui/standalone/roles/vbotka/freebsd_postinstall/) to configure `sysctl.conf`, `loader.conf`, `fstab`, ZFS, etc.

### Packages

Remote hosts:

- FreeBSD package or port `sysutils/iocage` (installed and activated on the host).

## Examples

- [522 iocage templates ansible-syslogng-*](https://ansible-collection-freebsd.readthedocs.io/en/latest/examples/522/example.html)
- [523 iocage template ansible-repos](https://ansible-collection-freebsd.readthedocs.io/en/latest/examples/523/example.html)
- [524 iocage template ansible-init](https://ansible-collection-freebsd.readthedocs.io/en/latest/examples/524/example.html)
- [527 iocage template ansible-pkg-repo](https://ansible-collection-freebsd.readthedocs.io/en/latest/examples/527/example.html)
- [529 iocage template ansible-init (local repo)](https://ansible-collection-freebsd.readthedocs.io/en/latest/examples/529/example.html)

## Variables

See the defaults:

```yaml
fit_debug: false
fit_debug2: false
fit_pkg_install: false
fit_sudo: false
fit_stop: true
fit_template: true
fit_templates: []
```

## Workflow

1. Change the shell on the remote host to `/bin/sh`, if necessary:

   ```bash
   ansible host -e 'ansible_shell_type=csh' \
                -e 'ansible_shell_executable=/bin/csh' \
                -a 'sudo pw usermod admin -s /bin/sh'
   ```

2. Install the role:

   ```bash
   ansible-galaxy role install vbotka.freebsd_iocage_template
   ```

   Install or update the collections, if necessary:

   ```bash
   ansible-galaxy collection install ansible.posix
   ansible-galaxy collection install community.general
   ```

3. Adjust the variables to fit your needs.

4. Create the playbook `iocage_template.yml`:

   ```yaml
   - hosts: host
     roles:
       - vbotka.freebsd_iocage_template
   ```

   and the inventory file `hosts`:

   ```ini
   [host]
   <host-ip-or-fqdn>

   [host:vars]
   ansible_connection=ssh
   ansible_user=admin
   ansible_become=true
   ansible_become_method=sudo
   ansible_python_interpreter=auto_silent
   ```

5. Create and configure iocage templates:

   Add `-e fit_debug=true` to see details in the commands below. Some tasks
   provide additional details when you set `-e fit_debug2=true`.

   Check the syntax of the play:

   ```bash
   ansible-playbook iocage_template.yml --syntax-check
   ```

   Display variables:

   ```bash
   ansible-playbook iocage_template.yml -t fit_debug -e fit_debug=true
   ```

   Dry-run the play and display the potential differences:

   ```bash
   ansible-playbook iocage_template.yml -CD
   ```

   Run the playbook. The role is idempotent. If you're sure the configuration is
   correct, you can run the complete play:

   ```bash
   ansible-playbook iocage_template.yml
   ```

## References

- [FreeBSD Handbook: Jails](https://docs.freebsd.org/en/books/handbook/jails/)
- [iocage - documentation](https://iocage.readthedocs.io/en/latest/)
- [GitHub: iocage](https://github.com/iocage/iocage)

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)

## Author Information

[Vladimir Botka](https://botka.info)
