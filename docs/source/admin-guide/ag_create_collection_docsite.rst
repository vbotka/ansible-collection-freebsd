.. _ag_create_collection_docsite:

Create a collection docsite
***************************

See `Creating a collection docsite <https://ansible.readthedocs.io/projects/antsibull-docs/collection-docs/>`_.

For example, assume the collection is installed in the directory::

  ~/.ansible/collections/ansible_collections/vbotka/freebsd/

Activate a `Python virtual environment`_ (``env``), then build the collection
docsite from this directory:

.. code-block:: console

   (env) > cd ~/.ansible/collections/ansible_collections/vbotka/freebsd/
   (env) > python3 -m pip install ansible-core antsibull-docs
   (env) > export ANSIBLE_COLLECTIONS_PATH=~/.ansible/collections
   (env) > antsibull-docs lint-collection-docs --plugin-docs .
   (env) > mkdir dest
   (env) > chmod go-w dest  # antsibull-docs requires the directory to be writable only by its owner
   (env) > antsibull-docs sphinx-init --use-current --squash-hierarchy vbotka.freebsd --dest-dir dest
   (env) > cd dest
   (env) > python3 -m pip install -r requirements.txt
   (env) > ./build.sh

.. note::

   To keep the collection directory clean, you can create ``dest`` outside the
   collection tree (for example, ``~/dest``) and pass its path to ``--dest-dir``.

Upon a successful build, you will see a message similar to::

  The HTML pages are in build/html.
  ~/.ansible/collections/ansible_collections/vbotka/freebsd/dest

Open the local documentation page in a browser::

  ~/.ansible/collections/ansible_collections/vbotka/freebsd/dest/build/html/index.html

.. seealso::

   * `Documenting collections <https://docs.ansible.com/ansible/latest/dev_guide/developing_collections_documenting.html#documenting-collections>`_
   * `docs directory <https://docs.ansible.com/ansible/latest/dev_guide/developing_collections_structure.html#docs-directory>`_
