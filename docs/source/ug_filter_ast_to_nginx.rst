.. _ug_filter_ast_to_nginx:

.. index::
   single: filter vbotka.freebsd.ast_to_nginx; Filter ast_to_nginx
   single: ast_to_nginx; Filter ast_to_nginx

Filter vbotka.freebsd.ast_to_nginx
----------------------------------

Uses `crossplane`_ to convert an `AST`_ (Abstract Syntax Tree) list of
directive objects into `NGINX`_ configuration text.

.. hint::

   View the documentation from the command line:

   .. code:: console

      (env) > ansible-doc -t filter vbotka.freebsd.ast_to_nginx

.. note::

   This filter requires `crossplane`_ to be installed on the Ansible controller.

.. seealso::

   * :ref:`ug_filter_to_ast`
   * Ansible Galaxy `filter ast_to_nginx`_
