# LUMIX S5II / S5IIX QEMU Research Reference

通用 QEMU 仿真测试框架（公开版） / Independent generic QEMU validation harness.

本仓库与独立影音推流参考项目配套，但**不是完整的 S5II 或 S5IIX 机型模拟器**，没有迁移机型专用 QEMU 源码和固件。本版从官方 QEMU 的通用 ARM `virt` 机器开始，验证隔离启动、QMP 握手、CPU 数、内存与退出。既不加载相机镜像，也不连接真实设备或网络。

## 复测

依赖 Python 3.10+（无第三方 Python 包）与官方 `qemu-system-aarch64`（如 Debian / Ubuntu 的 `qemu-system-arm` 包）。从 [QEMU 官方下载页](https://www.qemu.org/download/) 获取你的系统支持的版本；可按上游构建说明仅构建 AArch64 system 目标。

```sh
python -m unittest -v test_qmp.py
python qemu_smoke.py --dry-run
python qemu_smoke.py --output local-smoke.json
```

2026-12-21 [GitHub Actions 实测通过](https://github.com/1400073430-eng/lumix-s5m2-qemu-reference/actions/runs/50821423344)：QEMU 8.2.2，2 个 vCPU、128 MiB、初始暂停状态、正常退出。若未安装 QEMU，程序明确失败，不会将模拟 JSON 单元测试标记为整机启动成功。

## 文件

- `qemu_smoke.py`: 本地 stdio QMP 测试器、隔离虚拟机参数及结果输出。
- `test_qmp.py`: 七个独立的协议和参数单元测试（使用合成 QMP JSON）。
- `validation.json`: 主机单元测试及真实通用 QEMU CI 结果与限制。
- `SCOPE.md`: 研究层级、发布边界和审核流程。
- `.github/workflows/smoke.yml`：标准 Ubuntu QEMU 软件包的通用虚拟机自动验收。

## 已审核通用工具迁移

见 [迁移批次说明](MIGRATION.md) 和 [3项合成测试结果](migration-validation.json)。通用上游源码归档校验/解包、脱敏本地 PCAP 元数据统计以及上游许可文本已加入。未分发历史归档、机型专用代码或真实数据。

## 研究状态

此前私有研究记录了相机菜单/控制和本地传输控制握手，但原厂实时图像输出、原厂音视频编码、机内推流尚未验收。对应的通用独立主机侧推流实验另见 [LUMIX streaming reference](https://github.com/1400073430-eng/lumix-s5m2-streaming-reference)。这两个项目均不代表原厂固件已完成移植。

## 许可证及依赖

本仓库原创测试框架和文档采用 MIT；QEMU 本身是独立的上游软件，按其自身许可证使用。未捆绑 QEMU 二进制、厂商固件、密钥、NAND、SDK、私有日志或机型专用代码。任何新增迁移资料需先完成来源、版权、敏感内容与发布范围审查。

公开参考：[QEMU ARM virt 文档](https://www.qemu.org/docs/master/system/arm/virt.html) · [QMP 参考手册](https://www.qemu.org/docs/master/interop/qemu-qmp-ref.html)。
