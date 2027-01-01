.. _dg_clone_git:

Clone Git repository
--------------------

Ansible requires collections to be placed inside an
``ansible_collections/<namespace>/<collection>`` directory structure. Create
that directory layout (for example, under ``/scratch/collections``) and clone
the ``devel`` branch into ``freebsd``:

.. code-block:: console

   (env) > mkdir -p /scratch/collections/ansible_collections/vbotka
   (env) > cd /scratch/collections/ansible_collections/vbotka
   (env) > git clone -b devel https://github.com/vbotka/ansible-collection-freebsd.git freebsd

In the same shell, export ``ANSIBLE_COLLECTIONS_PATH``:

.. code-block:: console

   (env) > export ANSIBLE_COLLECTIONS_PATH=/scratch/collections

In your Python virtual environment, verify that the collection is visible:

.. code-block:: console

   (env) > ansible-galaxy collection list vbotka.freebsd

   # /scratch/collections/ansible_collections
   Collection     Version
   -------------- -------
   vbotka.freebsd 1.1.1