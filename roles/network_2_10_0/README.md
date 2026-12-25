# freebsd_network

[![Build Status](https://app.travis-ci.com/vbotka/ansible-freebsd-network.svg?branch=master)](https://app.travis-ci.com/vbotka/ansible-freebsd-network)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-freebsd-network)](https://github.com/vbotka/ansible-freebsd-network/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.network](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/network/).

[Ansible role](https://galaxy.ansible.com/vbotka/freebsd_network/) to configure the network on FreeBSD.

## Requirements

None.

## Role Variables

Look at `defaults` and examples in `vars`.

## Dependencies

### Collections

- [community.general](https://github.com/ansible-collections/community.general/)
- [vbotka.freebsd](https://github.com/ansible-collections/ansible-collection-freebsd/)

**Note:** The tasks in `tasks/ethname.yml` use the module
`vbotka.freebsd.service` from the `vbotka.freebsd` collection.

## Workflow

1. Change the shell on the remote host to `/bin/sh`, if necessary:

   ```bash
   ansible host -e 'ansible_shell_type=csh ansible_shell_executable=/bin/csh' -a 'sudo pw usermod user -s /bin/sh'
   ```

2. Install the role:

   ```bash
   ansible-galaxy role install vbotka.freebsd_network
   ```

3. Adjust the variables to fit your needs.

4. Create the playbook `freebsd-network.yml`:

   ```yaml
   - hosts: host
     roles:
       - vbotka.freebsd_network
   ```

5. Configure the system:

   ```bash
   ansible-playbook freebsd-network.yml
   ```

## References

- [FreeBSD Handbook: Network](https://docs.freebsd.org/en/books/handbook/network/)
- [FreeBSD Handbook: Virtualization](https://docs.freebsd.org/en/books/handbook/virtualization/)
- [FreeBSD Handbook: Advanced Networking](https://docs.freebsd.org/en/books/handbook/advanced-networking/)
- [FreeBSD Handbook: Gateways and Routes](https://docs.freebsd.org/en/books/handbook/advanced-networking/#network-routing)

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)

## Author Information

[Vladimir Botka](https://botka.info)
