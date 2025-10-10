# ComfyUI 图片回调节点扩展

一个专注于图片回调的 ComfyUI 自定义节点，支持多张图片的数组回调，并支持任务UUID标识。

## 功能特性

### 🎯 图片回调节点 (ImageCallbackNode)

- **多张图片支持**: 处理 `images` 数组，支持批量图片处理
- **任务UUID**: 支持自定义任务UUID，用于标识和追踪
- **图片保存**: 可选择是否保存图片到指定目录
- **格式支持**: PNG/JPEG/WEBP 三种格式
- **质量控制**: 可配置图片质量 (1-100)
- **元数据支持**: 可选择是否添加 EXIF 元数据
- **详细回调信息**: 返回 JSON 格式的详细回调信息

## 安装方法

1. 将 `comfyui_callback` 文件夹复制到 ComfyUI 的 `custom_nodes` 目录
2. 重启 ComfyUI 服务器
3. 在节点菜单中找到 "callback" 分类

## 使用方法

### 图片回调节点

1. 添加 "图片回调节点" 到工作流
2. 连接图片输入（支持多张图片）
3. 配置任务UUID和其他参数
4. 执行工作流，查看回调结果和保存的文件

#### 参数说明
- `task_uuid`: 任务唯一标识符，用于追踪和标识任务
- `callback_url`: 回调地址，处理完成后会发送POST请求到此URL
- `save_images`: 是否保存图片到文件系统
- `output_path`: 图片保存的目录路径
- `image_format`: 图片格式 (PNG/JPEG/WEBP)
- `quality`: 图片质量 (1-100)
- `include_metadata`: 是否包含EXIF元数据

## 回调功能

### 回调请求
如果设置了 `callback_url`，节点会在处理完成后自动发送POST请求到指定URL，请求体为JSON格式：

```json
{
  "task_uuid": "task-12345-abcde",
  "message": "图片处理完成",
  "images": [
    "callback/task-12345-abcde_1703123456_000.png",
    "callback/task-12345-abcde_1703123456_001.png",
    "callback/task-12345-abcde_1703123456_002.png"
  ]
}
```

如果 `save_images` 设置为 `false`，则 `images` 数组为空：

```json
{
  "task_uuid": "task-12345-abcde",
  "message": "图片处理完成",
  "images": []
}
```

### 回调请求详情
- **方法**: POST
- **Content-Type**: application/json
- **超时时间**: 10秒
- **请求头**: `{"Content-Type": "application/json"}`

## 开发说明

### 文件结构
```
comfyui_callback/
├── __init__.py          # 扩展入口
├── nodes.py            # 节点实现
├── example_workflow.json # 示例工作流
├── requirements.txt    # 依赖包列表
└── README.md          # 说明文档
```

### 添加新节点类型

1. 在 `nodes.py` 中创建新的节点类
2. 实现 `INPUT_TYPES`、`RETURN_TYPES` 和 `FUNCTION`
3. 在 `__init__.py` 中注册新节点
4. 更新 `NODE_CLASS_MAPPINGS` 和 `NODE_DISPLAY_NAME_MAPPINGS`

## 故障排除

### 常见问题

1. **节点不显示**: 检查 `__init__.py` 中的映射配置
2. **Webhook 失败**: 检查 URL 和网络连接
3. **文件保存失败**: 检查输出路径权限

### 调试方法

1. 查看 ComfyUI 控制台输出
2. 检查文件系统权限
3. 验证输入数据格式

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 更新日志

### v2.0.0
- 简化设计，专注于图片回调
- 支持多张图片的数组回调
- 去掉前端功能，专注后端
- 优化代码结构和性能
