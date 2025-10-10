"""
ComfyUI 图片回调节点实现

提供图片回调功能：
1. 图片回调节点 - 处理多张图片并回调，支持任务UUID
"""

import json
import time
import os
import requests
from PIL import Image
import numpy as np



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
                "save_images": ("BOOLEAN", {"default": True}),
                "output_path": ("STRING", {"default": "output/callback"}),
                "image_format": (["PNG", "JPEG", "WEBP"], {"default": "PNG"}),
                "quality": ("INT", {"default": 95, "min": 1, "max": 100, "step": 1}),
                "include_metadata": ("BOOLEAN", {"default": True}),
            }
        }
    
    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("images", "callback_info")
    FUNCTION = "image_callback"
    OUTPUT_NODE = False
    
    def image_callback(self, images, task_uuid="", save_images=True, 
                      output_path="output/callback", image_format="PNG", 
                      quality=95, include_metadata=True):
        """处理图片并回调"""
        try:
            # 获取图片信息
            batch_size = images.shape[0]
            image_info = {
                "task_uuid": task_uuid,
                "batch_size": batch_size,
                "image_shape": images.shape,
                "timestamp": time.time(),
                "format": image_format,
                "quality": quality
            }
            
            saved_files = []
            
            if save_images:
                # 确保输出目录存在
                os.makedirs(output_path, exist_ok=True)
                timestamp = int(time.time())
                
                for i, image in enumerate(images):
                    # 转换图像格式
                    i_array = 255. * image.cpu().numpy()
                    img = Image.fromarray(np.clip(i_array, 0, 255).astype(np.uint8))
                    
                    # 生成文件名
                    if task_uuid:
                        filename = f"{task_uuid}_{timestamp}_{i:03d}.{image_format.lower()}"
                    else:
                        filename = f"callback_{timestamp}_{i:03d}.{image_format.lower()}"
                    filepath = os.path.join(output_path, filename)
                    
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
                    
                    # 添加元数据
                    if include_metadata:
                        try:
                            exif_dict = {
                                "Software": "ComfyUI Image Callback Node",
                                "DateTime": time.strftime("%Y:%m:%d %H:%M:%S"),
                                "ImageDescription": f"ComfyUI Callback Image {i+1}"
                            }
                            img.save(filepath, exif=exif_dict)
                        except:
                            pass  # 如果元数据保存失败，继续执行
                
                image_info["saved_files"] = saved_files
                image_info["file_count"] = len(saved_files)
            
            # 构建回调信息
            callback_data = {
                "task_uuid": task_uuid,
                "message": "图片处理完成",
                "images": saved_files if save_images else []
            }
            
            # 控制台输出
            print(f"[图片回调节点] 任务UUID: {task_uuid}")
            print(f"[图片回调节点] 处理了 {batch_size} 张图片")
            if save_images:
                print(f"[图片回调节点] 保存了 {len(saved_files)} 个文件到 {output_path}")
            
            # 返回回调信息
            callback_info = json.dumps(callback_data, ensure_ascii=False, indent=2)
            
            return (images, callback_info)
            
        except Exception as e:
            error_msg = f"图片回调错误: {str(e)}"
            print(f"[图片回调节点] {error_msg}")
            return (images, error_msg)



# 导出节点类映射
NODE_CLASS_MAPPINGS = {
    "ImageCallbackNode": ImageCallbackNode
}

# 节点显示名称映射
NODE_DISPLAY_NAME_MAPPINGS = {
    "ImageCallbackNode": "图片回调节点"
}
