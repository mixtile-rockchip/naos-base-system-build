NAOS_LAYOUT_FILE := "${THISDIR}/files/${MACHINE}.json"
NAOS_OTA_OVERLAY := "${THISDIR}/../../../meta-naos/recipes-naos/ota/files/rootfs"
NAOS_OTA_OVERLAY:append:mixtile-edge2 = " ${NAOS_ROCKCHIP_LAYER_DIR}/recipes-naos/ota/files/edge2-rootfs"
NAOS_RESOURCE_FILE = "resource.img"

# naos-image tracks the layout, certificate and every overlay file in its
# assembly task signature, in addition to the producer task dependencies.
