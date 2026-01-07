# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

block_cipher = None

# 应用信息
APP_NAME = 'TATool_MikuUI'
APP_VERSION = '1.0.0'

# 收集所有需要的数据文件
datas = [
    ('resources', 'resources'),  # QSS样式文件
    ('models', 'models'),  # AI模型文件（如果存在）
    ('config', 'config'),  # 配置文件
]

# 收集所有需要的二进制文件
binaries = []

# 隐藏导入（PyInstaller可能无法自动检测的模块）
hiddenimports = [
    'PySide6.QtCore',
    'PySide6.QtGui', 
    'PySide6.QtWidgets',
    'PySide6.QtMultimedia',
    'PySide6.QtMultimediaWidgets',
    'PIL',
    'PIL.Image',
    'cv2',
    'numpy',
    'torch',
    'torchvision',
    'basicsr',
    'basicsr.archs',
    'basicsr.archs.rrdbnet_arch',
    'realesrgan',
    'realesrgan.archs',
    'facexlib',
    'gfpgan',
    # 字幕生成器相关
    'whisper',
    'whisper.model',
    'whisper.audio',
    'whisper.decoding',
    'whisper.timing',
    'moviepy',
    'moviepy.editor',
    'moviepy.video.io.VideoFileClip',
    'moviepy.audio.io.AudioFileClip',
    'ffmpeg',
    # AI对话相关
    'zhipuai',
    'openai',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 不显示控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='resources/images/icon.ico' if Path('resources/images/icon.ico').exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=APP_NAME,
)
