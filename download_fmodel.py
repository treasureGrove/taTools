"""
FModel 下载脚本
自动下载并配置 FModel
"""
import requests
import zipfile
import os
from pathlib import Path
import sys

def download_fmodel():
    """下载并安装 FModel"""
    
    print("=" * 60)
    print("FModel 下载器")
    print("=" * 60)
    
    # 目标目录
    tools_dir = Path(__file__).parent / 'tools' / 'FModel'
    tools_dir.mkdir(parents=True, exist_ok=True)
    
    zip_path = tools_dir / 'FModel.zip'
    exe_path = tools_dir / 'FModel.exe'
    
    # 检查是否已安装
    if exe_path.exists():
        print(f"\n✓ FModel 已安装在: {exe_path}")
        response = input("\n是否重新下载？(y/N): ")
        if response.lower() != 'y':
            print("取消下载")
            return True
    
    print("\n正在下载 FModel...")
    
    # 尝试多个下载地址
    urls = [
        "https://github.com/4sval/FModel/releases/latest/download/FModel.zip",
        "https://cdn.fmodel.app/d/FModel.zip",
    ]
    
    downloaded = False
    for url in urls:
        try:
            print(f"\n尝试从: {url}")
            response = requests.get(url, stream=True, timeout=60)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            print(f"文件大小: {total_size / 1024 / 1024:.2f} MB")
            
            with open(zip_path, 'wb') as f:
                downloaded_size = 0
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        if total_size > 0:
                            percent = (downloaded_size / total_size) * 100
                            print(f"\r下载进度: {percent:.1f}%", end='')
            
            print("\n✓ 下载完成！")
            downloaded = True
            break
            
        except Exception as e:
            print(f"\n✗ 下载失败: {e}")
            if zip_path.exists():
                zip_path.unlink()
            continue
    
    if not downloaded:
        print("\n所有下载地址都失败了")
        print("\n请手动下载:")
        print("1. 访问: https://fmodel.app/download")
        print(f"2. 下载后解压到: {tools_dir}")
        return False
    
    # 解压
    try:
        print("\n正在解压...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(tools_dir)
        
        zip_path.unlink()
        
        if exe_path.exists():
            print(f"\n✓ FModel 安装成功！")
            print(f"位置: {exe_path}")
            print(f"\n使用方法:")
            print(f"1. 运行主程序: python main.py")
            print(f"2. 点击 'UE5 ASSET READER'")
            print(f"3. 点击 '🚀 启动FModel' 按钮")
            return True
        else:
            print("\n⚠ 解压后未找到 FModel.exe")
            print(f"请检查目录: {tools_dir}")
            return False
            
    except Exception as e:
        print(f"\n✗ 解压失败: {e}")
        return False

if __name__ == "__main__":
    try:
        success = download_fmodel()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n用户取消")
        sys.exit(1)
