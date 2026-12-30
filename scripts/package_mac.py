#!/usr/bin/env python3
"""Make Cherry-mac.zip: unzip it, double-click "Cherry OS.utm", press play (needs UTM).

usage: package_mac.py ARM64.iso OUT.zip
"""
import gzip
import plistlib
import sys
import uuid
import zipfile
from pathlib import Path

DISK = Path(__file__).resolve().parent / "macvm" / "disk.qcow2.gz"  # empty 32 GB


def drive(name, kind, interface, readonly):
    return {"Identifier": str(uuid.uuid4()).upper(), "ImageName": name, "ImageType": kind,
            "Interface": interface, "InterfaceVersion": 1, "ReadOnly": readonly}


def config():
    return {
        "Backend": "QEMU", "ConfigurationVersion": 4,
        "Information": {"Name": "Cherry OS", "IconCustom": False,
                        "UUID": str(uuid.uuid4()).upper()},
        "System": {"Architecture": "aarch64", "Target": "virt", "CPU": "default",
                   "CPUCount": 4, "MemorySize": 4096, "CPUFlagsAdd": [], "CPUFlagsRemove": [],
                   "ForceMulticore": False, "JITCacheSize": 0},
        "QEMU": {"UEFIBoot": True, "Hypervisor": True, "RNGDevice": True, "AdditionalArguments": [],
                 "BalloonDevice": False, "DebugLog": False, "PS2Controller": False,
                 "RTCLocalTime": False, "TPMDevice": False, "TSO": False,
                 "InterruptRemapping": True, "MemoryLock": True},
        "Display": [{"Hardware": "virtio-gpu-gl-pci", "DynamicResolution": False,
                     "NativeResolution": True, "UpscalingFilter": "Linear",
                     "DownscalingFilter": "Linear"}],
        "Drive": [drive("cherry.iso", "CD", "USB", True),
                  drive("disk.qcow2", "Disk", "VirtIO", False)],
        "Network": [{"Hardware": "virtio-net-pci", "Mode": "Shared", "IsolateFromHost": False,
                     "MacAddress": "52:54:00:%02X:%02X:%02X" % tuple(uuid.uuid4().bytes[:3]),
                     "PortForward": []}],
        "Sound": [{"Hardware": "intel-hda"}],
        "Input": {"UsbBusSupport": "3.0", "UsbSharing": False, "MaximumUsbShare": 3},
        "Serial": [],
        "Sharing": {"ClipboardSharing": True, "DirectoryShareMode": "None",
                    "DirectoryShareReadOnly": False},
    }


def package(iso, out):
    base = "Cherry OS.utm/"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as made:
        made.writestr(base + "config.plist", plistlib.dumps(config()))
        made.writestr(base + "Data/disk.qcow2", gzip.decompress(DISK.read_bytes()))
        made.write(iso, base + "Data/cherry.iso")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    package(sys.argv[1], sys.argv[2])
