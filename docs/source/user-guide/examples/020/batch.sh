#!/usr/bin/bash

# shellcheck disable=SC1091
. ../defaults/batch

# Destroy jails in batch.
if [ "${VBOTKA_FREEBSD_BATCH:-}" = "true" ]; then
    ansible-playbook -i hosts -i iocage.ini -e debug=false -e dry_run=false pb-iocage-swarms-destroy.yml
fi

# Create templates in example 202.
if [ "${VBOTKA_FREEBSD_BATCH:-}" = "true" ]; then
    (cd ../202 && cp files/pk_admins.txt.orig files/pk_admins.txt && ansible-playbook -i iocage.ini vbotka.freebsd.pb_iocage_template.yml && cp files/pk_admins.txt.san files/pk_admins.txt)
fi

# Templates.
ssh admin@iocage_05 sudo iocage list -lt | tee out/out-01.txt
ssh admin@iocage_06 sudo iocage list -lt | tee out/out-02.txt

# Create jails.
ansible-playbook -i iocage.ini -e debug=true pb-iocage-swarms-create.yml | tee out/out-03.txt

# Graph.
ansible-inventory -i hosts --graph | tee out/out-04.txt 

# Jails.
ssh admin@iocage_05 sudo iocage list -l | tee out/out-05.txt
ssh admin@iocage_06 sudo iocage list -l | tee out/out-06.txt

# Test.
ansible-playbook -i hosts pb-test.yml | tee out/out-07.txt
# ansible-playbook -i hosts pb-test-properties.yml
# ansible-playbook -i hosts pb-test-hostuuid.yml
# ansible-playbook -i hosts pb-test-connection.yml

# Do not destroy jails in batch. (The jails are used in 021, 030.)

touch .done
