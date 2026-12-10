# MDM (Mobile Device Management)

Endpoint management for corporate devices. Reference patterns:

| Platform | Tool |
|----------|------|
| Windows | Intune / Group Policy (see `windows/gpo/`) |
| macOS | Jamf / Kandji / Intune |
| iOS/Android | Intune / Jamf / Google Endpoint |
| Linux | Ansible (`iac/ansible/`) + fleet management |

## Baseline

- Full-disk encryption enforced
- Screen lock <5min, remote wipe capability
- Managed apps only; no sideloading
- OS updates within 30 days of release
- Device cert for Wi-Fi/VPN via SCEP/NDES
