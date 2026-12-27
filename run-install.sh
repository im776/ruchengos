#!/usr/bin/env bash
# 在 chroot 里完成 dpkg 收尾并安装 Rucheng OS 的全部软件包
cd /home/wangcheng/ruchengos
./chroot.sh dpkg --configure -a >> /home/wangcheng/ruchengos/install.log 2>&1
./chroot.sh apt-get install -y --no-install-recommends $(cat packages.txt) >> /home/wangcheng/ruchengos/install.log 2>&1
rc=$?
echo "INSTALL_EXIT=$rc" >> /home/wangcheng/ruchengos/install.log
exit $rc
