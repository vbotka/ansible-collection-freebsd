#!/usr/bin/bash

# shellcheck disable=SC1091
. ../defaults/batch

ansible-playbook -i iocage.ini pb.yml | tee out/out-01.txt
