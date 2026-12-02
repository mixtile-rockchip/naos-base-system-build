python () {
    for name in ("NAOS_DISK_ENCRYPTION", "NAOS_SYSTEM_ENCRYPTION", "NAOS_DATA_ENCRYPTION"):
        if d.getVar(name) not in ("0", "1"):
            bb.fatal("%s must be 0 or 1" % name)

    system = d.getVar("NAOS_SYSTEM_ENCRYPTION") == "1"
    data = d.getVar("NAOS_DATA_ENCRYPTION") == "1"
    if system and not data:
        bb.fatal("System encryption requires userdata encryption")

    q900 = d.getVar("MACHINE") == "radxa-airbox-q900"
    edge2 = d.getVar("MACHINE") == "mixtile-edge2"
    if q900:
        system_provider = "qcs9075-hwkm"
        data_provider = "qcs9075-hwkm"
    elif edge2:
        # The RK3568 vendor BL32 does not enumerate the kernel trusted-keys
        # TA; both keys use the verified RK HUK/KeyBox TA instead.
        system_provider = "rk3568-huk-keybox"
        data_provider = "rk3568-huk-keybox"
    else:
        system_provider = "rk3588-huk"
        data_provider = "rk3588-tee-trusted"
    if system and d.getVar("NAOS_SYSTEM_ENCRYPTION_PROVIDER") != system_provider:
        bb.fatal("System encryption requires a device-bound system key provider")
    if data and d.getVar("NAOS_DATA_ENCRYPTION_PROVIDER") != data_provider:
        bb.fatal("Userdata encryption requires a device-bound trusted key provider")
}
