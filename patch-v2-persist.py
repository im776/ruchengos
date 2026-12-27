#!/usr/bin/env python3
"""v2：禁用 casper 自动分区 + GRUB 菜单加持久化条目"""
root = "/home/wangcheng/ruchengos/rootfs"

# 1) 禁用 casper 自动在空余空间建持久化分区（避免改分区表）
p = root + "/usr/share/initramfs-tools/scripts/casper"
s = open(p).read()
if "find_or_create_persistent_partition $parentdev 1>&2" in s and "[rucheng] 禁用" not in s:
    s = s.replace("                find_or_create_persistent_partition $parentdev 1>&2",
                  "                # [rucheng] 禁用自动分区，避免改动磁盘分区表\n                : # find_or_create_persistent_partition $parentdev 1>&2")
    open(p, "w").write(s)
    print("casper auto-partition disabled")

# 2) build-iso.sh 的 GRUB 菜单
p = "/home/wangcheng/ruchengos/build-iso.sh"
s = open(p).read()
start = s.index('menuentry "Rucheng OS 1.0 (Live)"')
end = s.index('menuentry "Power off"')
new = '''menuentry "Rucheng OS 1.0 (Live, persistent)" --class ubuntu {
    linux /casper/vmlinuz boot=casper quiet splash persistent locale=zh_CN.UTF-8
    initrd /casper/initrd.img
}
menuentry "Rucheng OS 1.0 (Live, no save)" --class ubuntu {
    linux /casper/vmlinuz boot=casper quiet splash nopersistent locale=zh_CN.UTF-8
    initrd /casper/initrd.img
}
menuentry "Rucheng OS 1.0 (Safe graphics)" --class ubuntu {
    linux /casper/vmlinuz boot=casper nomodeset quiet splash persistent locale=zh_CN.UTF-8
    initrd /casper/initrd.img
}
'''
s = s[:start] + new + s[end:]
open(p, "w").write(s)
print("grub entries updated")
