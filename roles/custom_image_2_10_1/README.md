# freebsd_custom_image

[![Documentation Status](https://readthedocs.org/projects/ansible-freebsd-custom-image/badge/?version=latest)](https://ansible-freebsd-custom-image.readthedocs.io/en/latest/)
[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)
[![GitHub tag](https://img.shields.io/github/v/tag/vbotka/ansible-freebsd-custom-image)](https://github.com/vbotka/ansible-freebsd-custom-image/tags)

This role is included in the collection [vbotka.freebsd](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/) as [vbotka.freebsd.custom_image](https://galaxy.ansible.com/ui/repo/published/vbotka/freebsd/content/role/custom_image/).

[Ansible role](https://galaxy.ansible.com/vbotka/freebsd_custom_image/) to download, mount, and customize FreeBSD system images.

[Documentation at Read the Docs](https://ansible-freebsd-custom-image.readthedocs.io).

## Requirements

### Collections

- `ansible.posix`
- `community.general`

### Roles

- [ansible_lib](https://galaxy.ansible.com/vbotka/ansible_lib)

## Notes

- By default, the role is not idempotent. At least 4 tasks will be reported as
  changed: (1) create memory disk, (2) mount `mdX` partitions, (3) unmount mount
  points, and (4) detach memory disk.

- Setting `cimage_umount=false` will keep the memory disk attached and the
  partitions mounted. This will make the role idempotent.

- The role doesn't support check and diff mode (`--check --diff`).

## References

- [Memory Disks - FreeBSD Handbook](https://docs.freebsd.org/en/books/handbook/disks/#disks-virtual)
- [Wireless Networks - FreeBSD Handbook](https://docs.freebsd.org/en/books/handbook/network/#network-wireless)

## License

[![license](https://img.shields.io/badge/license-BSD-red.svg)](https://docs.freebsd.org/en/articles/bsdl-gpl/)

## Author Information

[Vladimir Botka](https://botka.info)
