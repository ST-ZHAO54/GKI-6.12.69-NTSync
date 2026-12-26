# GKI-6.12.69-NTSync（纯净 GKI + NTSync，适配 FolkPatch）

本仓库通过 GitHub Actions 构建**纯净的 Google GKI `android16-6.12`（默认 `2026-03` = `6.12.69-android16-6`）内核**，静态开启 `CONFIG_NTSYNC=y`，**不集成 KernelSU**，用于搭配 **FolkPatch（APatch / KernelPatch）** 使用。

> 适用于运行 `6.12.69-android16-6-*-4k` GKI 内核的已解锁机型（如一加 15T `PLZ110`）。

## 补丁与构建原理

- 内核源码：`common-android16-6.12-2026-03`（自动固定到该分支最新的 `_r*` tag）
- NTSync 补丁：使用 [WildKernels/kernel_patches](https://github.com/WildKernels/kernel_patches) 中的：
  - `common/ntsync/ntsync_compat_android16-6.12.patch`
  - `common/ntsync/ntsync_base.patch`
- 构建前会移除 `android16-6.12` 自带的不完整 `ntsync.c` / `ntsync.h` 桩文件，再应用完整补丁，并在 `arch/arm64/configs/gki_defconfig` 中开启 `CONFIG_NTSYNC=y`。
- 构建系统：Kleaf (`tools/bazel build --config=fast //common:kernel_aarch64`)。
- CI 会自动校验最终 `.config` 中的 `CONFIG_NTSYNC=y` 以及镜像内的 `ntsync` 符号字符串。

## 产物说明

每次构建会生成：

- `AK3-GKI-*-NTSync.zip`：AnyKernel3 卡刷包（推荐用 Kernel Flasher 刷入）
- `Image`：原始 `arm64` 内核镜像
- `ntsync-perm-apm.zip`：FolkPatch 的 APM 模块，开机后自动将 `/dev/ntsync` 设为 `0666` 并刷新 SELinux 上下文为 `u:object_r:gpu_device:s0`
- `SHA256SUMS.txt`：校验文件

## 刷入与使用步骤（保留 FolkPatch）

1. **备份当前分区（非常重要）**  
   打开 FolkPatch 管理器 → 备份，备份当前槽位的 `boot`、`init_boot`、`vendor_boot`。
2. **刷入新内核**  
   使用 Kernel Flasher 等工具刷入 `AK3-GKI-*-NTSync.zip`（**此时先别担心 Root 暂时失效**）。
3. **用 FolkPatch 修补新 `boot.img`**  
   提取当前槽位刷入后的 `boot.img`，在 FolkPatch 中用你的 SuperKey 修补并刷回，重启即可同时拥有 **FolkPatch + 原生 NTSync**。
4. **安装权限辅助模块**  
   在 FolkPatch 的 APM 模块页面安装 `ntsync-perm-apm.zip` 并重启。
5. **验证**  
   ```bash
   ls -lZ /dev/ntsync
   zcat /proc/config.gz | grep NTSYNC
   ```
   预期看到 `CONFIG_NTSYNC=y`，且 `/dev/ntsync` 权限为 `crw-rw-rw-`、SELinux 标签为 `u:object_r:gpu_device:s0`。

## 手动触发其他补丁级别

进入 **Actions → Build Clean GKI 6.12.69 with NTSync → Run workflow**，可修改 `os_patch_level`（例如 `2026-03` 对应 `6.12.69`、`2026-06` 对应 `6.12.81`、`2026-09` 对应 `6.12.92`）。
