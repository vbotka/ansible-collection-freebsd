.. _example_380:

380 Configure custom image
--------------------------

.. contents::
   :local:
   :depth: 1

.. index::
   single: role vbotka.freebsd.custom_image; Example 380
   single: vbotka.freebsd.custom_image; Example 380
   single: Raspberry Pi; Example 380
   single: aarch64; Example 380
   single: arm64-aarch64-RPI; Example 380
   single: RTL8188EU; Example 380
   single: /boot/loader.conf; Example 380
   single: /etc/rc.conf; Example 380
   single: /etc/wpa_supplicant.conf; Example 380
   single: wpa_supplicant; Example 380
   single: cimage_download; Example 380
   single: cimage_unpack; Example 380
   single: cimage_umount; Example 380
   single: pb.yml; Example 380

Use case
^^^^^^^^

Use the role `vbotka.freebsd.custom_image`_ to configure a custom image.

Tree
^^^^

::

  shell> tree .
  .
  ├── ansible.cfg
  ├── group_vars
  │   └── all
  │       └── vault.yml
  ├── hosts
  ├── host_vars
  │   └── images.example.com
  └── pb.yml

Synopsis
^^^^^^^^

* On ``images.example.com``, in the playbook ``pb.yml``, use the role
  `vbotka.freebsd.custom_image`_ to customize a FreeBSD image:

  * Download and unpack the image when enabled (``cimage_download``,
    ``cimage_unpack``).
  * Mount the image, configure the wireless adapter (``/boot/loader.conf``,
    ``/etc/rc.conf``) and `wpa_supplicant`_ (``/etc/wpa_supplicant.conf``)
    to connect to an access point on boot, and unmount the image.

Requirements
^^^^^^^^^^^^

* Role `vbotka.freebsd.custom_image`_
* Root privileges on the managed nodes

Notes
^^^^^

* ``ansible.cfg`` sets ``inventory = $PWD/hosts``, so ``-i hosts`` is omitted
  from the ``ansible-playbook`` commands.
* The FreeBSD build host ``images.example.com`` attaches the unpacked image
  as a memory disk (`mdconfig(8)`_), mounts it, applies the configuration
  files, and detaches it.

.. note::

   | `vbotka.freebsd.custom_image`_ is the role **custom_image** in the `collection vbotka.freebsd`_.
   | `vbotka.freebsd_custom_image`_ is the role **freebsd_custom_image** in the namespace `vbotka`_.

.. seealso::

   * `Get FreeBSD`_
   * `Memory Disks`_
   * `Wireless Networks`_
   * `RTL8188EU`_

ansible.cfg
^^^^^^^^^^^

.. literalinclude:: ansible.cfg
   :language: ini

hosts
^^^^^

.. literalinclude:: hosts
   :language: ini

host_vars
^^^^^^^^^

.. literalinclude:: host_vars/images.example.com
   :language: yaml+jinja
   :caption:

.. note::

   The default values of ``cimage_download`` and ``cimage_unpack`` are
   ``true``. Set them to ``false`` and enable them when needed.

.. hint::

   Put the variables ``my_access_point`` and ``my_password`` into a `vault`_
   file. For example, ``group_vars/all/vault.yml``.

Playbook pb.yml
^^^^^^^^^^^^^^^

.. literalinclude:: pb.yml
   :language: yaml+jinja

Playbook output - Display variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -t cimage_debug -e cimage_debug=true pb.yml

.. literalinclude:: out/out-01.txt
   :language: yaml+jinja
   :force:

Playbook output - Download images
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -t cimage_download -e cimage_download=true pb.yml

.. literalinclude:: out/out-02.txt
   :language: yaml+jinja
   :force:

Playbook output - Unpack images
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -t cimage_unpack -e cimage_unpack=true pb.yml

.. literalinclude:: out/out-03.txt
   :language: yaml+jinja
   :force:

.. note::

   This does not override already unpacked image(s).

Playbook output - Mount image
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -t cimage_mount pb.yml

.. literalinclude:: out/out-04.txt
   :language: yaml+jinja
   :force:

Playbook output - Customize image
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -t cimage_customize pb.yml

.. literalinclude:: out/out-05.txt
   :language: yaml+jinja
   :force:

Playbook output - Umount image
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: console

   (env) > ansible-playbook -t cimage_umount pb.yml

.. literalinclude:: out/out-06.txt
   :language: yaml+jinja
   :force:

Playbook output - Mount, customize, and unmount image
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The play is not idempotent when the image is unmounted. The default is
``cimage_umount=true``. In this case, at least three tasks report
``changed``. The image is mounted, unmounted, and the memory disk is detached.

.. code-block:: console

   (env) > ansible-playbook pb.yml

.. literalinclude:: out/out-07.txt
   :language: yaml+jinja
   :force:

Write the image file to USB
^^^^^^^^^^^^^^^^^^^^^^^^^^^

For example:

.. code-block:: console

   shell> dd if=FreeBSD-15.0-RELEASE-arm64-aarch64-RPI.img of=/dev/da1 bs=1m conv=sync status=progress
     5366611968 bytes (5367 MB, 5118 MiB) transferred 150.028s, 36 MB/s
   5120+0 records in
   5120+0 records out
   5368709120 bytes transferred in 150.164342 secs (35752224 bytes/sec)

.. note::

   FreeBSD was used to write the image. In Linux, use ``bs=1M``.

.. seealso::

   * `Writing an Image File to USB`_
   * `Best microSD Cards for Raspberry Pi 2025`_

Result
^^^^^^

MAC addresses are sanitized.

.. code-block:: console

   shell> ssh freebsd@10.1.0.16 dmesg

.. literalinclude:: out/out-08.txt
   :language: console
