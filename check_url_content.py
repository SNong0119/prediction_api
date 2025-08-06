#!/usr/bin/env python3
"""
URL内容检查工具
检查URL是否包含文件而不下载它
"""

import requests
import sys
from urllib.parse import urlparse, unquote
import mimetypes
import os


def check_url_content(url):
    """
    检查URL是否包含文件
    
    Args:
        url (str): 要检查的URL
    
    Returns:
        dict: 包含检查结果的字典
    """
    try:
        print(f"正在检查URL: {url}")
        
        # 发送HEAD请求，只获取响应头而不下载内容
        response = requests.head(url, allow_redirects=True, timeout=10)
        
        # 获取响应信息
        status_code = response.status_code
        headers = response.headers
        
        print(f"状态码: {status_code}")
        
        if status_code != 200:
            print(f"请求失败，状态码: {status_code}")
            return {"success": False, "status_code": status_code}
        
        # 分析响应头
        content_type = headers.get('content-type', '').lower()
        content_length = headers.get('content-length')
        content_disposition = headers.get('content-disposition', '')
        
        print(f"Content-Type: {content_type}")
        if content_length:
            print(f"Content-Length: {content_length} bytes ({format_size(int(content_length))})")
        if content_disposition:
            print(f"Content-Disposition: {content_disposition}")
        
        # 从URL路径获取文件信息
        parsed_url = urlparse(url)
        path = unquote(parsed_url.path)
        filename = os.path.basename(path)
        
        print(f"URL路径: {path}")
        if filename:
            print(f"文件名: {filename}")
        
        # 判断是否为文件
        is_file = determine_if_file(content_type, content_disposition, filename, path)
        
        result = {
            "success": True,
            "status_code": status_code,
            "is_file": is_file,
            "content_type": content_type,
            "content_length": content_length,
            "filename": filename,
            "path": path,
            "headers": dict(headers)
        }
        
        # 打印结果
        print("\n" + "="*50)
        if is_file:
            print("✅ 这个URL指向一个文件")
            if filename:
                print(f"   文件名: {filename}")
                # 尝试根据扩展名猜测文件类型
                mime_type, _ = mimetypes.guess_type(filename)
                if mime_type:
                    print(f"   推测文件类型: {mime_type}")
            if content_length:
                print(f"   文件大小: {format_size(int(content_length))}")
        else:
            print("❌ 这个URL可能不是指向文件")
            if 'text/html' in content_type:
                print("   这看起来是一个网页")
            elif 'application/json' in content_type:
                print("   这看起来是JSON数据")
            elif content_type.startswith('text/'):
                print("   这看起来是文本内容")
        
        print("="*50)
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"请求错误: {e}")
        return {"success": False, "error": str(e)}
    except Exception as e:
        print(f"未知错误: {e}")
        return {"success": False, "error": str(e)}


def determine_if_file(content_type, content_disposition, filename, path):
    """
    根据多个因素判断URL是否指向文件
    """
    # 检查Content-Disposition头
    if 'attachment' in content_disposition.lower():
        return True
    
    # 检查Content-Type
    file_content_types = [
        'application/octet-stream',
        'application/pdf',
        'application/zip',
        'application/x-zip-compressed',
        'application/msword',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats',
        'image/',
        'video/',
        'audio/',
        'application/x-',
        'application/vnd.',
    ]
    
    for file_type in file_content_types:
        if content_type.startswith(file_type):
            return True
    
    # 检查文件扩展名
    if filename and '.' in filename:
        ext = filename.lower().split('.')[-1]
        common_file_extensions = {
            'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx',
            'jpg', 'jpeg', 'png', 'gif', 'bmp', 'svg', 'webp',
            'mp4', 'avi', 'mov', 'wmv', 'flv', 'webm',
            'mp3', 'wav', 'ogg', 'flac', 'aac',
            'zip', 'rar', '7z', 'tar', 'gz', 'bz2',
            'exe', 'msi', 'dmg', 'pkg', 'deb', 'rpm',
            'txt', 'csv', 'xml', 'json', 'yaml', 'yml',
            'py', 'js', 'css', 'html', 'php', 'java', 'cpp', 'c',
            'iso', 'img', 'bin', 'dll', 'so',
        }
        if ext in common_file_extensions:
            return True
    
    # 检查路径是否看起来像文件路径
    if path and not path.endswith('/') and '.' in os.path.basename(path):
        return True
    
    # 如果Content-Type是text/html或类似的，通常不是文件
    if content_type.startswith('text/html') or content_type.startswith('application/json'):
        return False
    
    return False


def format_size(size_bytes):
    """
    格式化文件大小
    """
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"


def main():
    """
    主函数
    """
    if len(sys.argv) < 2:
        print("使用方法: python check_url_content.py <URL>")
        print("示例: python check_url_content.py https://example.com/file.pdf")
        return
    
    url = sys.argv[1]
    
    # 简单的URL格式检查
    if not url.startswith(('http://', 'https://')):
        print("警告: URL应该以 http:// 或 https:// 开头")
        url = 'https://' + url
    
    result = check_url_content(url)
    
    if not result["success"]:
        sys.exit(1)


if __name__ == "__main__":
    main()