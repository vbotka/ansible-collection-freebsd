# apache

[![Build Status](https://travis-ci.org/vbotka/ansible-apache.svg?branch=master)](https://travis-ci.org/vbotka/ansible-apache)
[![Documentation Status](https://readthedocs.org/projects/ansible-apache/badge/?version=latest)](https://ansible-apache.readthedocs.io/en/latest/?badge=latest)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-apache)](https://github.com/vbotka/ansible-apache/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.apache](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/apache/).

[Ansible role](https://galaxy.ansible.com/vbotka/apache/) to install and configure Apache.

[Documentation at Read the Docs](https://ansible-apache.readthedocs.io).

## Supported platforms

This role has been developed and tested on:

- [FreeBSD Supported Production Releases](https://www.freebsd.org/releases/)

## Requirements

### Collections

- `community.general`

### Roles

- [config_encoder_filters](https://galaxy.ansible.com/jtyr/config_encoder_filters)
- [ansible_lib](https://galaxy.ansible.com/vbotka/ansible_lib)

## Variables

Review `defaults` and examples in `vars`. By default, SSL is off:

```yaml
apache_ssl: false
```

Certificates are required to enable SSL:

```yaml
apache_ssl: true
apache_version: "24"
apache_SSLCertificateFile: "/usr/local/etc/apache{{ apache_version }}/server.crt"
apache_SSLCertificateKeyFile: "/usr/local/etc/apache{{ apache_version }}/server.key"
```

Virtual hosts are configured with optional redirection to SSL. By default,
virtual hosts for ports 80 and 443 are created, and port 80 is permanently
redirected to 443. An example is available in `vars`.

## Workflow

1. Change the shell on the remote host to `/bin/sh`, if necessary:

   ```bash
   ansible webserver -e 'ansible_shell_type=csh ansible_shell_executable=/bin/csh' -a 'sudo pw usermod freebsd -s /bin/sh'
   ```

2. Install the role:

   ```bash
   ansible-galaxy role install vbotka.apache
   ```

3. Adjust the variables to fit your needs.

4. Create the playbook `apache.yml`:

   ```yaml
   ---
   - hosts: webserver
     roles:
       - vbotka.apache
   ```

   and the inventory file `hosts`:

   ```ini
   [webserver]
   <webserver-ip-or-fqdn>

   [webserver:vars]
   ansible_connection=ssh
   ansible_user=freebsd
   ansible_become=true
   ansible_become_method=sudo
   ansible_python_interpreter=/usr/local/bin/python3.9
   ansible_perl_interpreter=/usr/local/bin/perl
   ```

5. Test the syntax:

   ```bash
   ansible-playbook apache.yml --syntax-check
   ```

6. Show variables:

   ```bash
   ansible-playbook apache.yml -t apache_debug -e apache_debug=true
   ```

7. Install packages:

   ```bash
   ansible-playbook apache.yml -t apache_pkg -e apache_install=true
   ```

8. Perform a dry run and show differences:

   ```bash
   ansible-playbook apache.yml --check --diff
   ```

9. Install and configure Apache:

   ```bash
   ansible-playbook apache.yml
   ```

10. Optionally, test the web server:

    - [W3C Markup Validation Service](https://validator.w3.org)
    - [SSL Labs](https://www.ssllabs.com)

## References

- [Apache HTTP Server Documentation](https://httpd.apache.org/docs/)
- [SSL/TLS Strong Encryption: Trunk: How-To](https://httpd.apache.org/docs/trunk/ssl/ssl_howto.html)
- [SSL/TLS Strong Encryption: 2.4: How-To](https://httpd.apache.org/docs/2.4/ssl/ssl_howto.html)
- [Multi-Processing Modules (MPMs)](https://httpd.apache.org/docs/2.4/mpm.html)
- [FreeBSD Handbook: Apache HTTP Server](https://docs.freebsd.org/en/books/handbook/network-servers/#network-apache)
- [DigitalOcean: Recommended Steps To Harden Apache HTTP on FreeBSD 12.0](https://www.digitalocean.com/community/tutorials/recommended-steps-to-harden-apache-http-on-freebsd-12-0)

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)

## Author Information

[Vladimir Botka](https://botka.info)
