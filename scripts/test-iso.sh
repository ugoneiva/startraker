#!/usr/bin/env bash
# Testa a ISO mais recente de out/ numa VM QEMU (UEFI, KVM, 4 vCPU, 6 GB, disco virtual de 40 GB).
# Uso: scripts/test-iso.sh [--bios] [--disco-novo]
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ISO=$(ls -t "$ROOT"/out/*.iso 2>/dev/null | head -1) || true
[[ -n ${ISO:-} ]] || { echo "Nenhuma ISO em out/. Gere com: sudo scripts/build-iso.sh" >&2; exit 1; }
VM=${VMDIR:-$HOME/.cache/startraker-vm}; mkdir -p "$VM"
DISK=$VM/disco.qcow2
[[ " $* " == *" --disco-novo "* ]] && rm -f "$DISK" "$VM/OVMF_VARS.fd"
[[ -f $DISK ]] || qemu-img create -f qcow2 "$DISK" 40G >/dev/null

FW=()
if [[ " $* " != *" --bios "* ]]; then
  [[ -f $VM/OVMF_VARS.fd ]] || cp /usr/share/edk2/x64/OVMF_VARS.4m.fd "$VM/OVMF_VARS.fd"
  FW=(-drive if=pflash,format=raw,readonly=on,file=/usr/share/edk2/x64/OVMF_CODE.4m.fd
      -drive if=pflash,format=raw,file="$VM/OVMF_VARS.fd")
fi
echo "ISO: $ISO"
exec qemu-system-x86_64 -enable-kvm -machine q35 -cpu host -smp 4 -m 6G "${FW[@]}" \
  -drive file="$DISK",if=virtio,format=qcow2 -cdrom "$ISO" -boot order=dc,menu=on \
  -device virtio-vga-gl -display gtk,gl=on -device intel-hda -device hda-duplex \
  -nic user,model=virtio-net-pci -usb -device usb-tablet
