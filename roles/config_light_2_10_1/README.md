# config_light

[![Build Status](https://travis-ci.org/vbotka/ansible-config-light.svg?branch=master)](https://travis-ci.org/vbotka/ansible-config-light)
[![Documentation Status](https://readthedocs.org/projects/ansible-config-light/badge/?version=latest)](https://ansible-config-light.readthedocs.io/en/latest/)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-config-light)](https://github.com/vbotka/ansible-config-light/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.config_light](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/config_light/).

[Ansible role](https://galaxy.ansible.com/vbotka/config_light/) to install packages and configure files, services, and handlers.

[Documentation at Read the Docs](https://ansible-config-light.readthedocs.io).

## Supported platforms

This role has been developed and tested on:

- [Ubuntu Supported Releases](http://releases.ubuntu.com/)
- [FreeBSD Supported Production Releases](https://www.freebsd.org/releases/)

## Requirements and dependencies

### Collections

- [ansible.posix](https://galaxy.ansible.com/ui/repo/published/ansible/posix/)
- [community.general](https://galaxy.ansible.com/ui/repo/published/community/general/)

### Optional packages

- `yamllint`

The `yamllint` utility is used by default to validate assembled data. See the
variables `cl_assemble_validate` and `cl_handlers_validate` in
`defaults/main.yml`.

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)

## Author Information

[Vladimir Botka](https://botka.info)
