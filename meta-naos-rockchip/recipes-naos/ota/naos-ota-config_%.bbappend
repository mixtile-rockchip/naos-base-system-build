FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI:append:mixtile-edge2 = " file://edge2-rootfs/etc/rauc/system.conf file://edge2-rootfs/etc/init.d/naos-boot-confirm"

# Keep the machine OTA configuration inside the package so the APK inventory
# and product SBOM record the same files that the assembly overlay installs.
do_install:append:mixtile-edge2() {
    install -Dm0755 ${UNPACKDIR}/edge2-rootfs/etc/init.d/naos-boot-confirm ${D}${sysconfdir}/init.d/naos-boot-confirm
    install -Dm0644 ${UNPACKDIR}/edge2-rootfs/etc/rauc/system.conf ${D}${sysconfdir}/rauc/system.conf
}
