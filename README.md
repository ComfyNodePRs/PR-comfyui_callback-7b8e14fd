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

## FastAPI 回调服务器

### 启动回调服务器

项目包含一个基于 FastAPI 的回调服务器，支持图片和视频回调：

```bash
# 启动 FastAPI 服务器
python fastapi_callback_server.py
```

### 服务器功能

- **端口**: 6688
- **地址**: http://localhost:6688
- **API文档**: http://localhost:6688/docs (Swagger UI)
- **状态页面**: http://localhost:6688/status
- **日志目录**: callback_logs/

### API 接口

#### 图片回调
- **POST** `/images_callback` - 接收图片回调请求

#### 视频回调
- **POST** `/videos_callback` - 接收视频回调请求

#### 其他接口
- **GET** `/` - 主页
- **GET** `/status` - 服务器状态
- **GET** `/logs` - 获取日志列表
- **GET** `/logs/{filename}` - 获取指定日志内容

### 服务器特性

- 基于 FastAPI 的高性能异步服务器
- 支持图片和视频回调
- 自动保存回调记录到JSON文件
- 检查文件是否存在
- 提供完整的API文档
- 支持CORS跨域请求

## 使用方法

### 图片回调节点

1. 添加 "图片回调节点" 到工作流（作为最后的输出节点）
2. 连接图片输入（支持多张图片）
3. 配置任务UUID和回调地址
4. 执行工作流，图片会自动保存并发送回调请求

#### 参数说明
- `task_uuid`: 任务唯一标识符，用于追踪和标识任务
- `callback_url`: 回调地址，处理完成后会发送POST请求到此URL
- `save_images`: 是否保存图片到文件系统
- `output_path`: 图片保存的目录路径
- `image_format`: 图片格式 (PNG/JPEG/WEBP)
- `quality`: 图片质量 (1-100)
- `include_metadata`: 是否包含EXIF元数据

## 回调功能



### 回调请求详情
- **方法**: POST
- **Content-Type**: application/json
- **超时时间**: 10秒
- **请求头**: `{"Content-Type": "application/json"}`

### 回调数据格式

图片回调节点会发送包含两种格式图片路径的JSON数据：

```json
{
  "task_uuid": "uuidbbb",
  "message": "图片处理完成",
  "images": [
    "callback/uuidbbb_1760090252_000.png",
    "callback/uuidbbb_1760090252_001.png"
  ],
  "comfyui_images": [
    "/api/view?filename=uuidbbb_1760090252_000.png&subfolder=callback&type=output",
    "/api/view?filename=uuidbbb_1760090252_001.png&subfolder=callback&type=output"
  ]
}
```

#### 字段说明
- `task_uuid`: 任务唯一标识符
- `message`: 处理完成消息
- `images`: 相对路径数组，用于文件系统访问
- `comfyui_images`: ComfyUI API 访问链接数组，可直接在浏览器中访问图片

## 开发说明

### 文件结构
```
comfyui_callback/
├── __init__.py              # 扩展入口
├── nodes.py                # 节点实现
├── fastapi_callback_server.py # FastAPI 测试回调服务器
├── requirements.txt        # 依赖包列表
└── README.md              # 说明文档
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
