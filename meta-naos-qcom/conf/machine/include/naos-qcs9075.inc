require conf/machine/include/qcom-qcs9100.inc

MACHINEOVERRIDES =. "naos-qcs9075:"
NAOS_SOC_FAMILY = "qcs9075"
NAOS_SBOM_RELEASE_OVERRIDES:pn-naos-core = "etc/naos-core/device.ini"

QCOM_BOOT_FILES_SUBDIR = "qcs9100"
QCOM_BOOT_FIRMWARE = "firmware-qcom-boot-qcs9100"
