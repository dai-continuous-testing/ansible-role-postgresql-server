import base64
from pathlib import Path
import unittest

import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.playbook.conditional import Conditional
from ansible.template import Templar


ROOT = Path(__file__).resolve().parents[1]


def load_yaml(path):
    with (ROOT / path).open() as source:
        return yaml.safe_load(source)


def task(path, name):
    return next(item for item in load_yaml(path) if item.get("name") == name)


def matches(conditions, variables):
    loader = DataLoader()
    conditional = Conditional(loader=loader)
    conditional.when = [conditions] if isinstance(conditions, str) else conditions
    return conditional.evaluate_conditional(
        Templar(loader=loader, variables=variables), variables
    )


class RedHatLogicTests(unittest.TestCase):
    def test_platform_guard(self):
        guard = task("tasks/main.yml", "fail if Red Hat family version is unsupported")
        for family, version, expected in [
            ("RedHat", "7", True),
            ("RedHat", "8", False),
            ("RedHat", "9", False),
            ("RedHat", "10", True),
            ("Debian", "7", False),
        ]:
            with self.subTest(family=family, version=version):
                self.assertEqual(
                    matches(guard["when"], {
                        "ansible_os_family": family,
                        "ansible_distribution_major_version": version,
                    }),
                    expected,
                )

    def test_module_disable_guard(self):
        guard = task("tasks/redhat-install.yml", "Disable the PostgreSQL module on EL8")
        encoded = lambda text: base64.b64encode(text.encode()).decode()
        for version, listing, state, expected in [
            ("8", "postgresql  15 [d]  client, server", None, True),
            ("8", "postgresql  15 [x]  client, server", "state=disabled\n", False),
            ("8", "postgresql  15 [e]  client, server", "state=enabled\n", True),
            ("8", "nodejs  20 [d]  common", None, False),
            ("9", "", None, False),
        ]:
            with self.subTest(version=version, listing=listing, state=state):
                variables = {
                    "ansible_distribution_major_version": version,
                    "postgresql_dnf_modules": {"stdout": listing},
                    "postgresql_module_file": {"stat": {"exists": state is not None}},
                    "postgresql_module_state": (
                        {"content": encoded(state)} if state is not None else {}
                    ),
                }
                self.assertEqual(matches(guard["when"], variables), expected)

    def test_repository_urls_follow_version_and_architecture(self):
        defaults = load_yaml("defaults/main.yml")
        for major, version, arch, repo_path, key in [
            ("8", "8.10", "x86_64", "rhel-8-x86_64", "PGDG-RPM-GPG-KEY-RHEL"),
            ("9", "9.9", "aarch64", "rhel-9.9-aarch64", "PGDG-RPM-GPG-KEY-AARCH64-RHEL"),
            ("9", "9.8", "ppc64le", "rhel-9.8-ppc64le", "RPM-GPG-KEY-PGDG-PPC64LE-RHEL8"),
        ]:
            with self.subTest(version=version, arch=arch):
                variables = dict(defaults, ansible_distribution_major_version=major,
                                 ansible_distribution_version=version, ansible_architecture=arch,
                                 postgresql_version=15)
                templar = Templar(loader=DataLoader(), variables=variables)
                self.assertEqual(
                    templar.template(defaults["postgresql_yum_repository_baseurl"]),
                    "https://download.postgresql.org/pub/repos/yum/15/redhat/" + repo_path,
                )
                self.assertEqual(
                    templar.template(defaults["postgresql_yum_repository_gpgkey"]),
                    "https://download.postgresql.org/pub/repos/yum/keys/" + key,
                )

    def test_epel_bootstrap_skips_existing_release(self):
        for name in ("Import the EPEL signing key", "Install epel-release"):
            condition = task("tasks/redhat-install.yml", name)["when"]
            for packages, expected in [({}, True), ({"epel-release": [{}]}, False)]:
                with self.subTest(task=name, packages=packages):
                    self.assertEqual(matches(condition, {"ansible_facts": {"packages": packages}}), expected)

    def test_service_starts_before_reload_on_fresh_install(self):
        tasks = load_yaml("tasks/redhat-install.yml")
        names = [item.get("name") for item in tasks]
        self.assertLess(
            names.index("Ensure PostgreSQL is started and enabled on boot."),
            names.index("Reload all conf files"),
        )


if __name__ == "__main__":
    unittest.main()
