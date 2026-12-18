.. _ug_introduction:

Introduction
************

.. index:: single: Managing BSD hosts with Ansible; Introduction
.. index:: single: result_format; Introduction
.. index:: single: venv — virtual environments; Introduction

This User's Guide explains how to install, configure, and use the
``vbotka.freebsd`` collection to deploy and manage FreeBSD systems and
`iocage(8)`_ jail-based infrastructure as code with Ansible. Built around the
principles of modularity, interoperability, and extensibility, the collection
provides reusable plugins, roles, and playbooks for flexible and testable
deployments.

The guide covers the following areas:

* **Installation**: Preparing the Ansible control node and installing the
  collection along with its required dependencies.

* **Plugins, Roles, and Playbooks**: Reference documentation for the shipped
  modules (``cgetent``, ``iocage``, ``service``, ``ucl``), ``iocage``
  inventory plugins (``iocage``, ``iocage2``), the ``jailexec`` connection
  plugin, filter and lookup plugins, system and service roles (covering
  networking, PF, ZFS, packages, Poudriere, web/proxy services, backups, and
  ``iocage`` hosts and templates), and ready-to-use playbooks.

* **Concepts and Best Practice**: Core design patterns and recommended
  workflows, including ``iocage`` tags, classes, project dictionaries, and
  the ``runner`` task workflow.

* **Examples and Q&A**: Reproducible, end-to-end examples—from ``iocage`` host
  preparation and plugin usage to multi-jail infrastructures—along with
  answers to common operational questions.

Before getting started, verify that your environment meets the platform and
collection requirements below:

* Supported systems: `FreeBSD Supported Production Releases`_
* Requirements:

  * `ansible.posix`_
  * `ansible.utils`_
  * `community.crypto`_
  * `community.general`_

.. note::

   * All collections listed in the above **Requirements** are included
     in the standard `Ansible distribution`_.

   * The roles may require other collections and/or roles not listed here. See
     each role's *requirements.yml* file and install the missing collections
     and/or roles manually when needed.

.. hint::

   * Run Ansible in a Python virtual environment. See `venv — Creation
     of virtual environments`_.

   * Use `result_format=yaml`_.

.. important::

   `Ansible claims`_:

   .. code-block:: text

       BSD support is important to us at Ansible. ... we have an active BSD
       community and strive to be as BSD-friendly as possible.

   Search the `official Ansible documentation`_ for the current status of
   FreeBSD support.
