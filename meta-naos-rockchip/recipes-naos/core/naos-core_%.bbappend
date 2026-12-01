FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI:append:mixtile-edge2 = " file://device.ini"
NAOS_SBOM_RELEASE_OVERRIDES:mixtile-edge2 = "etc/naos-core/device.ini"

# Keep the machine's Core configuration inside the package so its deployed
# payload hashes match the final image and the product SBOM.
do_install:append:mixtile-edge2() {
    install -Dm0600 ${UNPACKDIR}/device.ini ${D}${sysconfdir}/naos-core/device.ini
}
