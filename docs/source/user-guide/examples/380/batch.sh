#!/usr/bin/bash

# shellcheck disable=SC1091
. ../defaults/batch

# Restore vault.
cp group_vars/all/vault.yml.orig group_vars/all/vault.yml

# Customize image.
ansible-playbook pb.yml -t cimage_debug -e cimage_debug=true | tee out/out-01.txt
ansible-playbook pb.yml -t cimage_download -e cimage_download=true | tee out/out-02.txt
ansible-playbook pb.yml -t cimage_unpack -e cimage_unpack=true | tee out/out-03.txt
ansible-playbook pb.yml -t cimage_mount | tee out/out-04.txt
ansible-playbook pb.yml -t cimage_customize | tee out/out-05.txt
ansible-playbook pb.yml -t cimage_umount | tee out/out-06.txt
ansible-playbook pb.yml | tee out/out-07.txt

# ssh freebsd@10.1.0.16 dmesg | tee out/out-08.txt
# sed -E -i "s/[0-9a-fA-F:]{17}/11:22:33:44:55:66/" out/out-08.txt


# Sanitize vault.
cp group_vars/all/vault.yml.san group_vars/all/vault.yml

touch .done
