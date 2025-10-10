"""
ComfyUI 图片回调节点实现

提供图片回调功能：
1. 图片回调节点 - 处理多张图片并回调，支持任务UUID
"""
import time
import os
import json
import requests
from PIL import Image
import numpy as np
import folder_paths



class ImageCallbackNode:
    """
    图片回调节点 - 处理多张图片并回调
    """
    
    CATEGORY = "callback"
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),  # 多张图片输入
            },
            "optional": {
                "task_uuid": ("STRING", {"default": ""}),
                "callback_url": ("STRING", {"default": ""}),
                "save_images": ("BOOLEAN", {"default": True}),
                "output_path": ("STRING", {"default": "callback"}),
                "image_format": (["JPEG", "PNG", "WEBP"], {"default": "JPEG"}),
                "quality": ("INT", {"default": 95, "min": 1, "max": 100, "step": 1}),
                "include_metadata": ("BOOLEAN", {"default": True}),
            }
        }
    
    RETURN_TYPES = ()
    FUNCTION = "image_callback"
    OUTPUT_NODE = True
    
    def image_callback(self, images, task_uuid="", callback_url="", save_images=True, 
                      output_path="callback", image_format="PNG", 
                      quality=95, include_metadata=True):
        """处理图片并回调"""
        try:
            # 获取输出目录
            output_dir = folder_paths.get_output_directory()
            if output_path != "callback":
                # 如果指定了自定义路径，使用相对路径
                full_output_path = os.path.join(output_dir, output_path)
            else:
                full_output_path = os.path.join(output_dir, "callback")
            
            # 确保输出目录存在
            os.makedirs(full_output_path, exist_ok=True)
            
            # 获取图片信息
            batch_size = images.shape[0]
            timestamp = int(time.time())
            results = []
            saved_files = []
            
            for i, image in enumerate(images):
                # 转换图像格式
                i_array = 255. * image.cpu().numpy()
                img = Image.fromarray(np.clip(i_array, 0, 255).astype(np.uint8))
                
                # 生成文件名
                file_extension = "jpg" if image_format == "JPEG" else image_format.lower()
                if task_uuid:
                    filename = f"{task_uuid}_{timestamp}_{i:03d}.{file_extension}"
                else:
                    filename = f"callback_{timestamp}_{i:03d}.{file_extension}"
                
                filepath = os.path.join(full_output_path, filename)
                
                # 保存图像
                save_kwargs = {}
                if image_format == "JPEG":
                    save_kwargs["quality"] = quality
                    save_kwargs["optimize"] = True
                elif image_format == "WEBP":
                    save_kwargs["quality"] = quality
                    save_kwargs["method"] = 6
                
                img.save(filepath, format=image_format, **save_kwargs)
                saved_files.append(filepath)
                
                
                # 构建UI结果
                results.append({
                    "filename": filename,
                    "subfolder": output_path,
                    "type": "output"
                })
            
            # 构建回调信息 - 使用相对路径
            relative_files = []
            comfyui_images = []
            
            for file_path in saved_files:
                # 获取相对于输出目录的路径
                relative_path = os.path.relpath(file_path, output_dir)
                relative_files.append(relative_path)
                
                # 构建 ComfyUI 格式的访问链接
                filename = os.path.basename(file_path)
                comfyui_url = f"/api/view?filename={filename}&subfolder={output_path}&type=output"
                comfyui_images.append(comfyui_url)
            
            callback_data = {
                "task_uuid": task_uuid,
                "message": "图片处理完成",
                "images": relative_files,
                "comfyui_images": comfyui_images
            }
            # 控制台输出
            print(f"[图片回调节点] 任务UUID: {task_uuid}")
            print(f"[图片回调节点] 处理了 {batch_size} 张图片")
            print(f"[图片回调节点] 保存了 {len(saved_files)} 个文件到 {full_output_path}")
            
            # 发送回调请求
            if callback_url:
                try:
                    response = requests.post(
                        callback_url,
                        json=callback_data,
                        headers={"Content-Type": "application/json"},
                        timeout=10
                    )
                    print(f"[图片回调节点] 回调请求成功: {response.status_code}")
                except Exception as e:
                    print(f"[图片回调节点] 回调请求失败: {str(e)}")
            
            # 返回UI结果
            return {"ui": {"images": results}}
            
        except Exception as e:
            error_msg = f"图片回调错误: {str(e)}"
            print(f"[图片回调节点] {error_msg}")
            return {"ui": {"images": []}}



# 导出节点类映射
NODE_CLASS_MAPPINGS = {
    "ImageCallbackNode": ImageCallbackNode
}

# 节点显示名称映射
NODE_DISPLAY_NAME_MAPPINGS = {
    "ImageCallbackNode": "图片回调节点"
}
