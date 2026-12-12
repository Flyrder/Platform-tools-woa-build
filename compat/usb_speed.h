#pragma once
// USB hub query introduced in Windows 8, missing in some MinGW headers.
#ifndef IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX_V2
#define IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX_V2 CTL_CODE(FILE_DEVICE_USB, 279, METHOD_BUFFERED, FILE_ANY_ACCESS)
struct USB_NODE_CONNECTION_INFORMATION_EX_V2 {
    ULONG ConnectionIndex;
    ULONG Length;
    struct { ULONG Usb110:1, Usb200:1, Usb300:1, Reserved:29; } SupportedUsbProtocols;
    struct {
        ULONG DeviceIsOperatingAtSuperSpeedOrHigher:1, SuperSpeedCapable:1,
              DeviceIsOperatingAtSuperSpeedPlusOrHigher:1, PlusCapable:1, Reserved:28;
    } Flags;
};
static_assert(sizeof(USB_NODE_CONNECTION_INFORMATION_EX_V2) == 16);
#endif
