import importlib.util
from pathlib import Path
import re
import subprocess
import sys
import unittest

try:
    import yaml
except ImportError:
    yaml = None


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / ".ci/release-version.py"
spec = importlib.util.spec_from_file_location("release_version", SCRIPT)
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseVersionTests(unittest.TestCase):
    def test_hyphenated_machine_has_an_unambiguous_version(self):
        self.assertEqual(release.release_version("mixtile-core3588e-v2", "mixtile-core3588e-v2-1.0.0"), "1.0.0")
        self.assertEqual(release.release_version("board-v2", "board-v2-10.20.300"), "10.20.300")

    def test_tag_must_match_the_exact_machine(self):
        for tag in ("other-board-1.0.0", "board-v2-extra-1.0.0", "1.0.0", ""):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                release.release_version("board-v2", tag)

    def test_version_must_have_three_numeric_fields_without_suffixes(self):
        for version in ("v1.0.0", "1.0", "1.0.0.1", "1.0.0-dev", "1.0.0-r0",
                        "1.0.0+build", "01.0.0", "1.02.3", "1.2.03", "1.0.0\n"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                release.release_version("board", "board-" + version)

    def test_machine_does_not_allow_path_or_shell_injection(self):
        for machine in ("../board", "board/child", "board; command", "", "."):
            with self.subTest(machine=machine), self.assertRaises(ValueError):
                release.release_version(machine, machine + "-1.0.0")

    def test_cli_outputs_only_the_version(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--machine", "mixtile-core3588e-v2",
                                 "--tag", "mixtile-core3588e-v2-1.0.0"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "1.0.0\n")
        self.assertEqual(result.stderr, "")

    def test_cli_rejects_a_mismatched_board(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--machine", "board-v2",
                                 "--tag", "other-board-1.0.0"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")


@unittest.skipIf(yaml is None, "PyYAML is needed for the CI configuration check")
class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.config = yaml.safe_load((ROOT / ".gitlab-ci.yml").read_text())
        self.assertEqual(self.config["include"], [{"local": "/.ci/edge2.yml"}])
        edge2 = yaml.safe_load((ROOT / ".ci/edge2.yml").read_text())
        self.assertFalse(self.config.keys() & edge2.keys())
        self.config.update(edge2)

    def test_only_supported_machine_tags_create_pipelines(self):
        workflow = self.config["workflow"]["rules"]
        board_rules = [self.config[name]["rules"] for name in (".core3588e", ".edge2")]
        self.assertEqual(workflow[-1], {"when": "never"})
        self.assertEqual([rule["if"] for rule in workflow[:-1]], [rules[0]["if"] for rules in board_rules])
        for board, rules in zip(("mixtile-core3588e-v2", "mixtile-edge2"), board_rules):
            with self.subTest(board=board):
                self.assertEqual(rules[-1], {"when": "never"})
                self.assertEqual(rules[0]["when"], "on_success")
                prefix = "$CI_COMMIT_TAG =~ /"
                expression = rules[0]["if"]
                self.assertTrue(expression.startswith(prefix) and expression.endswith("/"))
                pattern = re.compile(expression[len(prefix):-1])
                for candidate in ("mixtile-core3588e-v2", "mixtile-edge2", "other-board"):
                    self.assertEqual(bool(pattern.fullmatch(candidate + "-10.2.30")), candidate == board)
                for invalid in ("", "main", board + "-01.2.3", board + "-1.0.0-rc1"):
                    self.assertIsNone(pattern.fullmatch(invalid))

    def test_tag_builds_only_supported_profiles_and_their_matching_apks(self):
        jobs = set()
        for machine, selector, suffix, profiles in (
                ("mixtile-core3588e-v2", ".core3588e", "", ("development", "production")),
                ("mixtile-edge2", ".edge2", "-edge2", ("development", "production"))):
            self.assertEqual(self.config[selector]["variables"]["MACHINE"], machine)
            for profile in profiles:
                inputs = f"build-{profile}-inputs{suffix}"
                image = f"build-{profile}-image{suffix}"
                apk = f"package-{profile}{suffix}"
                for name, base in ((inputs, ".yocto-inputs"), (image, ".yocto-image"), (apk, ".package-inputs")):
                    with self.subTest(name=name):
                        job = self.config[name]
                        self.assertEqual(job["extends"], [base, selector])
                        self.assertEqual(job["variables"]["NAOS_PROFILE"], profile)
                        self.assertNotIn("rules", job)
                    jobs.add(name)
                self.assertEqual(self.config[image]["needs"], [{"job": inputs, "artifacts": False}])
                self.assertEqual(self.config[apk]["needs"], [{"job": inputs, "artifacts": True}])
        self.assertEqual({name for name in self.config if name.startswith(("build-", "package-"))}, jobs)
        self.assertEqual(self.config[".yocto-image"]["variables"]["NAOS_PACKAGE"], "0")
        self.assertEqual(self.config[".yocto-inputs"]["variables"]["NAOS_PACKAGE"], "1")
        self.assertEqual(self.config[".yocto-inputs"]["artifacts"]["paths"], ["package/${NAOS_PROFILE}/${MACHINE}/"])
        self.assertIn("build/tmp/deploy/images/${MACHINE}/naos-${MACHINE}.img.xz",
                      self.config[".yocto-image"]["artifacts"]["paths"])
        self.assertEqual(self.config[".package-inputs"]["script"], ["sh .ci/package-apk.sh"])


if __name__ == "__main__":
    unittest.main()
