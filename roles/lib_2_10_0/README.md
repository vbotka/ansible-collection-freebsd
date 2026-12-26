# ansible_lib

[![Build Status](https://app.travis-ci.com/vbotka/ansible-lib.svg?branch=master)](https://app.travis-ci.com/vbotka/ansible-lib)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-lib)](https://github.com/vbotka/ansible-lib/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.lib](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/lib/).

[Ansible role](https://galaxy.ansible.com/vbotka/ansible_lib/) providing a library of Ansible tasks.

## Description

This role is a collection of independent tasks. Its purpose is to provide a library of reusable tasks that can be included in playbooks and other roles. For example:

```yaml
- name: Create groups of reachable and unreachable hosts.
  include_role:
    name: vbotka.ansible_lib
    tasks_from: al_hosts_reachable
```

See the comments in the tasks.

## Requirements

### Collections

- `community.general`

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)

## Author Information

[Vladimir Botka](https://botka.info)
