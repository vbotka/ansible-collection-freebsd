# freebsd_zfs

[![quality](https://img.shields.io/ansible/quality/27910)](https://galaxy.ansible.com/vbotka/freebsd_zfs)
[![Build Status](https://app.travis-ci.com/vbotka/ansible-freebsd-zfs.svg?branch=master)](https://app.travis-ci.com/vbotka/ansible-freebsd-zfs)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-freebsd-zfs)](https://github.com/vbotka/ansible-freebsd-zfs/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.zfs](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/zfs).

[Ansible role](https://galaxy.ansible.com/ui/standalone/roles/vbotka/freebsd_zfs/) for FreeBSD to configure ZFS.

## Requirements

### Collections

- `community.general`

### Roles

- `vbotka.freebsd_postinstall`

## Variables

See `defaults` and examples in `vars`.

## Workflow

1. Change the shell on the remote host to `/bin/sh`, if necessary:

   ```bash
   ansible host -e ansible_shell_type=csh -e ansible_shell_executable=/bin/csh -a 'sudo pw usermod user -s /bin/sh'
   ```

2. Install the roles:

   ```bash
   ansible-galaxy role install vbotka.freebsd_zfs
   ansible-galaxy role install vbotka.freebsd_postinstall
   ```

   If necessary, install the collection:

   ```bash
   ansible-galaxy collection install community.general
   ```

3. Adjust the variables to fit your needs.

4. Create the playbook `freebsd-zfs.yml`:

   ```yaml
   - hosts: host
     roles:
       - vbotka.freebsd_zfs
   ```

5. Configure the system:

   ```bash
   ansible-playbook freebsd-zfs.yml
   ```

## References

- [FreeBSD Handbook: The Z File System (ZFS)](https://docs.freebsd.org/en/books/handbook/zfs/)
- [FreeBSD Wiki: ZFS](https://wiki.freebsd.org/ZFS)
- [FreeBSD Wiki: ZFS Quick Start Guide](https://wiki.freebsd.org/ZFSQuickStartGuide)
- [FreeBSD Wiki: ZFS Tuning Guide](https://wiki.freebsd.org/ZFSTuningGuide)
- [FreeBSD Wiki: Category ZFS](https://wiki.freebsd.org/CategoryZfs)

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://www.freebsd.org/doc/en/articles/bsdl-gpl/article.html)

## Author Information

[Vladimir Botka](https://botka.info)
