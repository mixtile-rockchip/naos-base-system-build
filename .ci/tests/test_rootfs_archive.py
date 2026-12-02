"""Check the permissions emitted by the Alpine rootfs packager."""
import importlib.util
import os
from pathlib import Path
import stat
import tarfile
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "meta-naos/recipes-core/images/files/assemble-alpine-rootfs.py"
SPEC = importlib.util.spec_from_file_location("assemble_alpine_rootfs", SCRIPT)
rootfs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(rootfs)


class RootfsArchiveTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.tree = Path(work.name) / "rootfs"
        self.tree.mkdir()
        self.output = Path(work.name) / "rootfs.tar.gz"
        self.ownership = {}

    def fixture(self, name, host_mode, recorded_mode):
        path = self.tree / name
        if stat.S_ISDIR(recorded_mode):
            path.mkdir()
        else:
            path.touch()
        path.chmod(host_mode)
        st = path.lstat()
        self.ownership[st.st_dev, st.st_ino] = dict(mode=recorded_mode, uid=12, gid=34,
                                                   rdev=os.makedev(1, 3))

    def test_regular_file_execute_bits_follow_the_inode(self):
        cases = (
            ("avahi-daemon", 0o755, 0o644, 0o755),
            ("data", 0o600, 0o555, 0o444),
            ("setuid-helper", 0o751, 0o4551, 0o4551),
        )
        for name, host, recorded, _ in cases:
            self.fixture(name, host, stat.S_IFREG | recorded)
        rootfs.archive_rootfs(self.tree, self.output, 0, self.ownership)
        with tarfile.open(self.output) as archive:
            for name, _, _, expected in cases:
                with self.subTest(name=name):
                    entry = archive.getmember("./" + name)
                    self.assertEqual((entry.mode, entry.uid, entry.gid), (expected, 12, 34))

    def test_extra_execute_bits_on_set_id_record_fail_with_path(self):
        for flag in (stat.S_ISUID, stat.S_ISGID):
            with self.subTest(flag=flag):
                self.fixture("helper", 0o755, stat.S_IFREG | flag | 0o750)
                with self.assertRaisesRegex(RuntimeError, r"set-ID file: \./helper"):
                    rootfs.archive_rootfs(self.tree, self.output, 0, self.ownership)

    def test_directory_and_virtual_device_keep_the_recorded_permissions(self):
        self.fixture("directory", 0o750, stat.S_IFDIR | 0o640)
        self.fixture("device", 0o755, stat.S_IFCHR | 0o660)
        rootfs.archive_rootfs(self.tree, self.output, 0, self.ownership)
        with tarfile.open(self.output) as archive:
            directory = archive.getmember("./directory")
            self.assertTrue(directory.isdir())
            self.assertEqual(directory.mode, 0o640)
            device = archive.getmember("./device")
            self.assertTrue(device.ischr())
            self.assertEqual((device.mode, device.devmajor, device.devminor), (0o660, 1, 3))


if __name__ == "__main__":
    unittest.main()
