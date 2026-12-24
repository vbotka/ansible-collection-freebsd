# freebsd_nginx

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-freebsd-nginx)](https://github.com/vbotka/ansible-freebsd-nginx/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.nginx](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/nginx).

[Ansible role](https://galaxy.ansible.com/vbotka/freebsd_nginx/) to install, configure, and run Nginx on FreeBSD.

## Requirements

### Collections

- `community.general`

## Variables

Review `defaults` and examples in `vars`.

## Workflow

1. Change the shell on the remote host to `/bin/sh`, if necessary:

   ```bash
   ansible webserver -e 'ansible_shell_type=csh ansible_shell_executable=/bin/csh' -a 'sudo pw usermod freebsd -s /bin/sh'
   ```

2. Install the role and collections:

   ```bash
   ansible-galaxy role install vbotka.freebsd_nginx
   ansible-galaxy collection install community.general
   ansible-galaxy collection install vbotka.freebsd
   ```

3. Adjust the variables to fit your needs:

   - Review `defaults`.
   - Customize the variables.

4. Create the playbook `nginx.yml`:

   ```yaml
   - hosts: webserver
     roles:
       - vbotka.freebsd_nginx
   ```

   and the inventory file `hosts`:

   ```ini
   [webserver]
   <webserver-ip-or-fqdn>

   [webserver:vars]
   ansible_connection=ssh
   ansible_user=freebsd
   ansible_become=yes
   ansible_become_method=sudo
   ansible_python_interpreter=auto_silent
   ```

5. Install and configure Nginx:

   ```bash
   ansible-playbook nginx.yml
   ```

6. Test the web server:

   - [W3C Markup Validation Service](https://validator.w3.org)
   - [SSL Labs](https://www.ssllabs.com)

## References

- [Nginx Documentation](https://nginx.org/en/docs/)
- [DigitalOcean: How to Install Nginx on FreeBSD 11.2](https://www.digitalocean.com/community/tutorials/how-to-install-nginx-freebsd-11-2)
- [DigitalOcean: How to Secure Nginx with Let's Encrypt on FreeBSD](https://www.digitalocean.com/community/tutorials/how-to-secure-nginx-letsencrypt-freebsd)
- [FreeBSD Nginx Performance](https://devinteske.com/wp/freebsd-nginx-performance/)

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)

## Author Information

[Vladimir Botka](https://botka.info)
