#!/system/bin/sh
# Wait briefly for /dev/ntsync and ueventd to settle
i=0
while [ ! -e /dev/ntsync ] && [ "$i" -lt 30 ]; do
    sleep 1
    i=$((i + 1))
done

if [ -e /dev/ntsync ]; then
    chmod 0666 /dev/ntsync
    chcon u:object_r:gpu_device:s0 /dev/ntsync
fi
