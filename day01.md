#1. 
second@DESKTOP-I6EEPPQ:~/ops-journey$ uname -a && lsb_release -a

Linux DESKTOP-I6EEPPQ 6.18.58.1-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Tue Oct 27 00:24:11 UTC 2026 x86_64 x86_64 x86_64 GNU/Linux
No LSB modules are available.
Distributor ID: Ubuntu
Description:    Ubuntu 24.04.5 LTS
Release:        24.04
Codename:       noble

uname 输出底层的内核与硬件信息，lsb_release输出操作系统版本

#2. 
second@DESKTOP-I6EEPPQ:~/ops-journey$ lscpu | grep "Model name\|CPU(s):" && uptime

CPU(s):                                  16
Model name:                              12th Gen Intel(R) Core(TM) i5-12500H
NUMA node0 CPU(s):                       0-15
 12:00:23 up 53 min,  1 user,  load average: 0.20, 0.20, 0.14

 lscpu 列出cpu信息 grep筛选出含有“Model name”或者“CPU(s)”的条目，uptime输出运行时间

 #3. 
 second@DESKTOP-I6EEPPQ:~/ops-journey$ free -h

               total        used        free      shared  buff/cache   available
Mem:           7.6Gi       1.2Gi       6.3Gi       4.1Mi       284Mi       6.4Gi
Swap:          2.0Gi          0B       2.0Gi

free-h输出内存和交换空间的分配情况，重点关注available

#4. 
second@DESKTOP-I6EEPPQ:~/ops-journey$ df -h

Filesystem      Size  Used Avail Use% Mounted on
none            3.9G     0  3.9G   0% /usr/lib/modules/6.18.58.1-microsoft-standard-WSL2
/dev/sdb         97M   97M     0 100% /usr/src/linux-headers-6.18.58.1-microsoft-standard-WSL2
none            3.9G  4.0K  3.9G   1% /mnt/wsl
drivers         161G  131G   30G  82% /usr/lib/wsl/drivers
/dev/sdd       1007G  2.4G  954G   1% /
none            3.9G   36K  3.9G   1% /mnt/wslg
none            3.9G     0  3.9G   0% /usr/lib/wsl/lib
rootfs          3.8G  3.4M  3.8G   1% /init
none            3.9G  552K  3.9G   1% /run
none            3.9G     0  3.9G   0% /run/lock
none            3.9G     0  3.9G   0% /run/shm
none            3.9G   80K  3.9G   1% /mnt/wslg/versions.txt
none            3.9G   80K  3.9G   1% /mnt/wslg/doc
C:\             161G  131G   30G  82% /mnt/c
D:\             295G  149G  146G  51% /mnt/d
E:\             112G  103G  8.9G  93% /mnt/e
F:\             477G  336G  142G  71% /mnt/f
tmpfs           779M   20K  779M   1% /run/user/1000

df -h检查磁盘使用情况

#5. 
second@DESKTOP-I6EEPPQ:~/ops-journey$ ss -tulnp

Netid    State     Recv-Q    Send-Q        Local Address:Port        Peer Address:Port    Process                                   
udp      UNCONN    0         0                127.0.0.54:53               0.0.0.0:*                                                 
udp      UNCONN    0         0             127.0.0.53%lo:53               0.0.0.0:*                                                 
udp      UNCONN    0         0            10.255.255.254:53               0.0.0.0:*                                                 
udp      UNCONN    0         0                 127.0.0.1:323              0.0.0.0:*                                                 
udp      UNCONN    0         0                     [::1]:323                 [::]:*                                                 
tcp      LISTEN    0         4096             127.0.0.54:53               0.0.0.0:*                                                 
tcp      LISTEN    0         1000         10.255.255.254:53               0.0.0.0:*                                                 
tcp      LISTEN    0         4096          127.0.0.53%lo:53               0.0.0.0:*                                                 
tcp      LISTEN    0         511               127.0.0.1:37453            0.0.0.0:*        users:(("MainThread",pid=8306,fd=22))    
tcp      LISTEN    0         511               127.0.0.1:41383            0.0.0.0:*        users:(("MainThread",pid=8366,fd=33))    
tcp      LISTEN    0         511               127.0.0.1:16697            0.0.0.0:*        users:(("MainThread",pid=8366,fd=31))    

ss-tulnp 排查网络连通性和端口冲突，t-tcp  u-udp l-listening n-显示端口号 p-显示进程

#6. 
second@DESKTOP-I6EEPPQ:~/ops-journey$ ip a

1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00
    inet 127.0.0.1/8 scope host lo
       valid_lft forever preferred_lft forever
    inet 10.255.255.254/32 brd 10.255.255.254 scope global lo
       valid_lft forever preferred_lft forever
    inet6 ::1/128 scope host 
       valid_lft forever preferred_lft forever
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc mq state UP group default qlen 1000
    link/ether 00:15:5d:5d:39:87 brd ff:ff:ff:ff:ff:ff
    inet 172.30.38.2/20 brd 172.30.47.255 scope global eth0
       valid_lft forever preferred_lft forever
    inet6 fe80::215:5dff:fe5d:3987/64 scope link 
       valid_lft forever preferred_lft forever

ip a 即 ip address，列出所有网卡接口

#7. 
htop类似windows的任务管理器，包含lscpu、free、uptime的功能，并列出各进程的状态

#8. 
second@DESKTOP-I6EEPPQ:~/ops-journey$ sudo tail -f /var/log/syslog

[sudo] password for second: 
2026-12-01T12:19:43.080565+08:00 DESKTOP-I6EEPPQ systemd-timesyncd[110]: Timed out waiting for reply from 198.18.0.12:123 (ntp.ubuntu.com).
2026-12-01T12:20:14.225788+08:00 DESKTOP-I6EEPPQ wsl-pro-service[13143]: #033[33mWARNING#033[0m Daemon: could not connect to Windows Agent: could not get address: could not read agent port file "/mnt/c/Users/dell/.ubuntupro/.address": open /mnt/c/Users/dell/.ubuntupro/.address: no such file or directory
2026-12-01T12:20:14.225920+08:00 DESKTOP-I6EEPPQ wsl-pro-service[13143]: #033[33mWARNING#033[0m Exiting after <nil>: check if the Windows agent is installed and running.
2026-12-01T12:20:14.227419+08:00 DESKTOP-I6EEPPQ systemd[1]: wsl-pro.service: Deactivated successfully.
2026-12-01T12:20:25.580435+08:00 DESKTOP-I6EEPPQ systemd-timesyncd[110]: Timed out waiting for reply from 198.18.0.12:123 (ntp.ubuntu.com).
2026-12-01T12:23:58.580673+08:00 DESKTOP-I6EEPPQ systemd-timesyncd[110]: message repeated 2 times: [ Timed out waiting for reply from 198.18.0.12:123 (ntp.ubuntu.com).]
2026-12-01T12:28:16.611718+08:00 DESKTOP-I6EEPPQ systemd-timesyncd[110]: Contacted time server 198.18.0.12:123 (ntp.ubuntu.com).
2026-12-01T12:28:16.611991+08:00 DESKTOP-I6EEPPQ systemd-resolved[109]: Clock change detected. Flushing caches.
2026-12-01T12:29:34.531983+08:00 DESKTOP-I6EEPPQ systemd-timesyncd[110]: Timed out waiting for reply from 198.18.0.12:123 (ntp.ubuntu.com).
2026-12-01T12:33:50.032553+08:00 DESKTOP-I6EEPPQ systemd-timesyncd[110]: message repeated 3 times: [ Timed out waiting for reply from 198.18.0.12:123 (ntp.ubuntu.com).]

second@DESKTOP-I6EEPPQ:~/ops-journey$ sudo dmesg | grep -iE "error|fail|warning" | tail -n 15

[    0.099997] Failed to register legacy timer interrupt
[    0.245888] SGI XFS with ACLs, security attributes, realtime, verbose warnings, quota, no debug enabled
[    0.455576] RAS: Correctable Errors collector initialized.
[    2.343512] misc dxg: dxgk: dxgkio_is_feature_enabled: Ioctl failed: -22
[    2.345657] misc dxg: dxgk: dxgkio_query_adapter_info: Ioctl failed: -22
[    2.346363] misc dxg: dxgk: dxgkio_query_adapter_info: Ioctl failed: -22
[    2.347068] misc dxg: dxgk: dxgkio_query_adapter_info: Ioctl failed: -22
[    2.347930] misc dxg: dxgk: dxgkio_query_adapter_info: Ioctl failed: -2
[    2.349662] misc dxg: dxgk: dxgkio_query_adapter_info: Ioctl failed: -22
[    2.350167] misc dxg: dxgk: dxgkio_query_adapter_info: Ioctl failed: -22
[    2.350808] misc dxg: dxgk: dxgkio_query_adapter_info: Ioctl failed: -22
[    2.351739] misc dxg: dxgk: dxgkio_query_adapter_info: Ioctl failed: -2
[    6.366968] WSL (182) ERROR: CheckConnection: getaddrinfo() failed: -5

dmesg用来打印 Linux 内核从开机到现在记录的硬件与底层驱动日志,grep筛选，tail截取末尾，-n指定行数，-f追加输出
实战排查发现 root file system is compressed 警告，已取消 Windows 宿主机 D:\WSL\Ubuntu 的 NTFS 压缩属性解决

#9. 
second@DESKTOP-I6EEPPQ:~/ops-journey$ du -sh ~/*

240K    /home/second/ops-journey

du 查询磁盘使用量，-s汇总统计，-h转换成可读单位，~/*，~代表主目录，/*代表非隐藏项目

#10. 
ps -ef 枚举当前进行中的进程，可用grep筛选