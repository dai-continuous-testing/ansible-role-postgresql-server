Continuous Testing - PostgreSQL Server Ansible Role
=========

This role installs and uninstalls PostgreSQL for Linux hosts.

Requirements
------------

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

Set `postgresql_version` to select the PostgreSQL major version. Versions 15,
16, 17 and 18 are available through PGDG for RHEL 8 and 9, subject to PGDG
publishing the required packages for the target OS minor version and
architecture. Availability does not imply each version has been integration
tested with this role.

Ubuntu 22.04 is supported through the Debian-family APT flow. PostgreSQL 15,
16, 17 and 18 can be selected with `postgresql_version`, subject to
[PGDG APT repository](https://apt.postgresql.org/) package availability for
the target architecture. These versions have not all been integration tested
with this role.

| Distribution | Reported PostgreSQL version |
| ------------ | --------------------------- |
| RHEL 8.10 | 15 |
| RHEL 9.9 | 15 (existing data directory) |


Role Variables
--------------

| Name | Description                                                | Type | Default | Required |
|------|------------------------------------------------------------|:----:|:-----:|:-----:|
| state | Should the application be present or absent                | present, absent | present | no |
| postgresql_version | PostgreSQL major version to install (subject to PGDG availability) | string | 14 | no |
| postgresql_password | PostgresSQL user password for db connection                | string |  | yes |
| postgresql_port | Default PostgresSQL port number                            | number | 5432 | no |
| extra_postgresql_conf | Additional properties to be overriden in postgresql.conf   | dict | {} | no |
| postgresql_data_directory | Default PostgreSQL data directory path                     | string | /var/lib/pgsql/postgresql_version/data | no |
| backup_before_uninstall | Back up all databases before uninstall                     | boolean | False | no |


Example Playbook
----------------
### See the [working example](/example).