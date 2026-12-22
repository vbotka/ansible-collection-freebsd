# freebsd_dhcp

[![quality](https://img.shields.io/ansible/quality/27910)](https://galaxy.ansible.com/vbotka/freebsd_dhcp/)
[![Build Status](https://app.travis-ci.com/vbotka/ansible-freebsd-dhcp.svg?branch=master)](https://app.travis-ci.com/vbotka/ansible-freebsd-dhcp)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-freebsd-dhcp)](https://github.com/vbotka/ansible-freebsd-dhcp/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.dhcp](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/dhcp/).

[Ansible role](https://galaxy.ansible.com/vbotka/freebsd_dhcp/) to install and configure DHCP on FreeBSD.

## Requirements

### Collections

- `community.general`

## Role Variables

Review `defaults` and examples in `vars`.

## Workflow

1. Change the shell on the remote host to `/bin/sh`, if necessary:

   ```bash
   ansible dhcp.example.com -e 'ansible_shell_type=csh ansible_shell_executable=/bin/csh' -a 'sudo pw usermod freebsd -s /bin/sh'
   ```

2. Install the role:

   ```bash
   ansible-galaxy role install vbotka.freebsd_dhcp
   ```

3. Adjust the variables to fit your needs.

4. Create the playbook `freebsd-dhcp.yml`:

   ```yaml
   - hosts: dhcp.example.com
     roles:
       - role: vbotka.freebsd_dhcp
   ```

5. Run the playbook:

   Test the syntax:

   ```bash
   ansible-playbook --syntax-check freebsd-dhcp.yml
   ```

   Install packages:

   ```bash
   ansible-playbook -t bsd_dhcpd_packages -e bsd_dhcpd_install=true freebsd-dhcp.yml
   ```

   Inspect the variables:

   ```bash
   ansible-playbook -t bsd_dhcpd_debug -e bsd_dhcpd_debug=true freebsd-dhcp.yml
   ```

   Perform a dry run to see what will be configured:

   ```bash
   ansible-playbook --check --diff freebsd-dhcp.yml
   ```

   If the changes look right, run the playbook:

   ```bash
   ansible-playbook freebsd-dhcp.yml
   ```

## Firewall

If you use the PF firewall, add the following rules to `/etc/pf.conf`:

```
dhcp_ports="{ bootps, bootpc }"
pass quick on $if proto { tcp, udp } to $if port $dhcp_ports
```

## References

- [FreeBSD Handbook: Dynamic Host Configuration Protocol (DHCP)](https://www.freebsd.org/doc/handbook/network-dhcp.html)
- [Highly Available DHCP Server on FreeBSD](https://medium.com/@vermaden/highly-available-dhcp-server-on-freebsd-2bf81a5e4e77)
- [man dhcpd(8)](https://www.freebsd.org/cgi/man.cgi?query=dhcpd)
- [man dhcpd.conf(5)](https://www.freebsd.org/cgi/man.cgi?query=dhcpd.conf)
- [FreeBSD Forum: pf.conf rules for DHCP](https://forums.freebsd.org/threads/pf-conf-rules-for-dhcp.15213/)

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)

## Author Information

[Vladimir Botka](https://botka.info)
