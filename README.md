Continuous Testing - PostgreSQL Server Ansible Role
=========

This role installs and uninstalls PostgreSQL for Linux hosts.

Requirements
------------

The deployment must provide a target Python interpreter compatible with both
ansible-core and the operating system's DNF and SELinux Python bindings.
Select it in inventory using `ansible_python_interpreter` when necessary.
The RHEL task flow also requires the `ansible.posix` collection on the
controller (`ansible-galaxy collection install ansible.posix`).

| Target | Reported deployment combination |
| ------ | ------------------------------- |
| RHEL 8.10 | System platform-python 3.6 and ansible-core 2.16 or earlier |
| RHEL 9.9 | Default Python 3.9 and ansible-core 2.18 |

These are reported combinations, not a guarantee for every earlier core
version. Ansible-core 2.16 is upstream end-of-life; consult the applicable
[Ansible support matrix](https://docs.ansible.com/projects/ansible-core/2.16/reference_appendices/release_and_maintenance.html)
and vendor support policy. A newer interpreter alone does not ensure the
system DNF bindings are available to it.

On RHEL, enable the necessary BaseOS and AppStream repositories and, where
required, CodeReady Builder before running the role. The role installs the
official [EPEL release package](https://docs.fedoraproject.org/en-US/epel/getting-started/)
if missing and adds a signature-verified PGDG repository. Hosts need HTTPS
access to Fedora and PostgreSQL repository endpoints. If the EPEL release
package is missing, `gpg` or `gpg2` must be available to verify its key.
Repository and signing-key defaults can be overridden with
`postgresql_yum_repository_baseurl` and `postgresql_yum_repository_gpgkey`.
On RHEL 9, the default PGDG URL follows the installed OS minor version;
PGDG may stop publishing older minor versions, so check its
[repository guidance](https://yum.postgresql.org/news/repo-rpms-follow-os-minor-version/).

Compatibility matrix
--------------

| Distribution | PostgreSQL | Evidence |
| ------------ | ---------- | -------- |
| RHEL 8.10 | 15 | Reported in SA-63190 |
| RHEL 9.9 | 15 | Reported in SA-63190 with an existing data directory |

Fresh installation, rerun and uninstall on these systems require additional
integration validation. Red Hat-family version 7 is unsupported. Debian and
Ubuntu continue to use their existing APT task flow.


Role Variables
--------------

| Name | Description                                                | Type | Default | Required |
|------|------------------------------------------------------------|:----:|:-----:|:-----:|
| state | Should the application be present or absent                | present, absent | present | no |
| postgresql_version | PostgreSQL version to install (check compatibility matrix) | string | 14 | no |
| postgresql_password | PostgresSQL user password for db connection                | string |  | yes |
| postgresql_port | Default PostgresSQL port number                            | number | 5432 | no |
| extra_postgresql_conf | Additional properties to be overriden in postgresql.conf   | dict | {} | no |
| postgresql_data_directory | Default PostgreSQL data directory path                     | string | /var/lib/pgsql/postgresql_version/data | no |
| backup_before_uninstall | Back up all databases before uninstall                     | boolean | False | no |


Example Playbook
----------------
### See the [working example](/example).