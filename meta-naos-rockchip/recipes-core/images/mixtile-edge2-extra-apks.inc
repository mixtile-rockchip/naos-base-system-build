# WiFi/BT userspace for Mixtile Edge 2 (AP6275S): iw, wpa_supplicant, bluez.
# Extends the shared Alpine base lock without touching it: the base
# alpine-3.24-aarch64-packages.inc keeps other machines on their pinned closure.
# Dependencies already provided by the base lock: libnl3, libcrypto3, libssl3,
# dbus, dbus-libs, glib, libncursesw. New transitive inputs are locked here.
SRC_URI += " \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/iw-6.17-r0.apk;name=edge2iw;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/wpa_supplicant-2.11-r4.apk;name=edge2wpa;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/wpa_supplicant-openrc-2.11-r4.apk;name=edge2wpaopenrc;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/ifupdown-ng-wifi-0.13.0-r0.apk;name=edge2ifupwifi;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/pcsc-lite-libs-2.4.0-r4.apk;name=edge2pcsc;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/bluez-5.86-r2.apk;name=edge2bluez;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/bluez-openrc-5.86-r2.apk;name=edge2bluezopenrc;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/json-c-0.18-r1.apk;name=edge2jsonc;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/readline-8.3.3-r1.apk;name=edge2readline;unpack=0 \
    ${ALPINE_MIRROR}/${ALPINE_BRANCH}/main/${ALPINE_ARCH}/eudev-libs-3.2.14-r6.apk;name=edge2eudev;unpack=0 \
"
SRC_URI[edge2iw.sha256sum] = "21664411ffc3d612a8b467bea9b9c2d4cf15588dc1c4b16950d0f42b392d2c9e"
SRC_URI[edge2wpa.sha256sum] = "efaaf2cf6a5e02f83f7e803de605e075b1a6411b97d6b3dedc0bbc3a80f2008b"
SRC_URI[edge2wpaopenrc.sha256sum] = "f0cf2dd41ebe0df4b1408a64692a23bd9232044bb01efe3e808cc4fb278dabae"
SRC_URI[edge2ifupwifi.sha256sum] = "19827106fd859b0f47f0269408d8728e834777c724fa8885b220908bbcbe67b7"
SRC_URI[edge2pcsc.sha256sum] = "c83dc3ba5a15ae9e3bfe3f50d6322ffab7949863376f5d88ae6773a6884ec8df"
SRC_URI[edge2bluez.sha256sum] = "faf854384370a6b1231b36fd43ab3ed13f0e75057c11906dc9386c68e8cbc078"
SRC_URI[edge2bluezopenrc.sha256sum] = "1c7119513b9d330bd867e13fae0a360c81606ae64b674e51415e159129e2e530"
SRC_URI[edge2jsonc.sha256sum] = "2b9ac9f748f4c7b8a19edd51f3ae4cdf4275541763058381627f55a8bbf71ae6"
SRC_URI[edge2readline.sha256sum] = "9f0ae0923c02b0d6aba62e9173542b65396ba3f0efefcbf087ea32f1120e7b34"
SRC_URI[edge2eudev.sha256sum] = "330022dcf23de371d8df9b08f9bf9c9e98ced062b7352b518ee977dcaf977956"
