# 通用工具迁移批次 / Reviewed generic tools

2026-12-21：从以前的私有实验归档选择可独立使用的通用工具。没有迁入机型专用硬件模型、启动配置、厂商组件或用于修改设备的工具；此批次仍不能直接启动相机固件。

## 可公开复用部分

| 文件 | 用途 | 处理 |
| --- | --- | --- |
| `legacy-tools/source_inputs.py` | 验证固定名称的上游 QEMU 源码归档及依赖 | 原样 |
| `legacy-tools/SHA256SUMS` | 历史本地归档的 SHA-256 清单，仅上游源码名称 | 原样，不含归档本身 |
| `legacy-tools/unpack-qemu.py` | 本地核验后解压通用构建源 | 改用 Python 安全数据提取过滤器 |
| `legacy-tools/pcap-summary.py` | 现有本地捕获文件的以太网/USB 类别统计 | 脱敏适配，不输出文件名、地址、时间戳、请求字段或载荷 |
| `upstream-licenses/` | QEMU 上游 GPL/LGPL 许可文本与许可声明 | 保留原许可，重复的 GPL 文本只保存一份 |

`.gitignore` 的工作、输入和本地环境规则已合并，避免重复文件。

## 复测

在 `legacy-tools/` 中运行 `python -m unittest -v test_legacy.py`，3项合成测试通过（源码归档清单及哈希拒绝、以太网统计及截断拒绝、USB 元数据统计）。测试不使用真实捕获、设备或源码归档。需要 Python 3.12+ 使用安全归档数据提取过滤器。

历史源码归档的 SHA256 清单对应原来的本地打包文件，不保证等同于官方 QEMU 下载站压缩包，也不提供这些压缩包。对实际构建，优先从 [QEMU 官网](https://www.qemu.org/download/) 使用官方发行版并按上游文档验证。当前批次未执行旧源码归档提取或旧机型构建；通用虚拟机已通过独立的 GitHub Actions 验收。

## 许可证

MIT 仅覆盖本仓库原创通用工具与文档。`upstream-licenses/` 是原上游许可文本供参考，不代表 QEMU 代码或厂商固件被分发、也不改变其许可。机型专用和未审核材料继续留在私有研究环境。
