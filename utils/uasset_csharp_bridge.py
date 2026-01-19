"""
UAsset C# 库桥接器
通过 subprocess 调用 UAssetGUI/UAssetAPI 或使用 pythonnet 调用 C# 库
"""
import subprocess
import json
import os
from pathlib import Path
from typing import Optional, Dict, Any


class UAssetCSharpBridge:
    """
    使用 C# 库解析 UAsset 的桥接器
    
    需要安装:
    1. 方案A: 下载 UAssetGUI - https://github.com/atenfyr/UAssetGUI/releases
    2. 方案B: pip install pythonnet (然后需要编译 UAssetAPI.dll)
    """
    
    def __init__(self, uasset_gui_path: Optional[str] = None):
        """
        初始化桥接器
        
        Args:
            uasset_gui_path: UAssetGUI.exe 的路径（如果使用 subprocess 方式）
        """
        self.uasset_gui_path = uasset_gui_path
        self.use_pythonnet = False
        
        # 尝试导入 pythonnet
        try:
            import clr
            self.use_pythonnet = True
            print("✓ 检测到 pythonnet，将使用 .NET 集成方式")
        except ImportError:
            print("⚠ 未安装 pythonnet，将使用 subprocess 方式")

    def parse_with_uassetgui_cli(self, file_path: str) -> Dict[str, Any]:
        """
        通过 UAssetGUI CLI 模式解析文件
        
        注意：UAssetGUI 主要是 GUI 工具，CLI 功能有限
        这个方法需要自定义的 CLI 包装器
        """
        if not self.uasset_gui_path or not os.path.exists(self.uasset_gui_path):
            return {
                'error': 'UAssetGUI 路径未设置或不存在',
                'solution': '请下载 UAssetGUI: https://github.com/atenfyr/UAssetGUI/releases'
            }
        
        try:
            # 这里需要一个自定义的 CLI 包装器
            # 因为 UAssetGUI 本身不提供命令行接口
            result = subprocess.run(
                [self.uasset_gui_path, '--export-json', file_path],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return json.loads(result.stdout)
            else:
                return {'error': result.stderr}
                
        except Exception as e:
            return {'error': str(e)}
    
    def parse_with_pythonnet(self, file_path: str, dll_path: str) -> Dict[str, Any]:
        """
        通过 pythonnet 直接调用 UAssetAPI.dll
        
        Args:
            file_path: .uasset 文件路径
            dll_path: UAssetAPI.dll 的路径
        
        Returns:
            解析结果字典
        """
        if not self.use_pythonnet:
            return {
                'error': '需要安装 pythonnet',
                'install': 'pip install pythonnet'
            }
        
        try:
            import clr
            
            # 加载 UAssetAPI.dll
            if not os.path.exists(dll_path):
                return {
                    'error': f'UAssetAPI.dll 不存在: {dll_path}',
                    'solution': '请从 https://github.com/atenfyr/UAssetAPI 编译或下载 DLL'
                }
            
            clr.AddReference(dll_path)
            from UAssetAPI import UAsset
            from System import String
            
            # 加载资产
            asset = UAsset(String(file_path))
            
            # 提取数据
            result = {
                'file_path': file_path,
                'engine_version': str(asset.GetEngineVersion()),
                'custom_version_container': [],
                'exports': [],
                'imports': [],
                'name_map': []
            }
            
            # 提取名称映射
            for i, name in enumerate(asset.GetNameMapIndexList()):
                result['name_map'].append({
                    'index': i,
                    'name': str(name)
                })
            
            # 提取导出
            for export in asset.Exports:
                export_data = {
                    'name': str(export.ObjectName),
                    'class_index': str(export.ClassIndex),
                    'super_index': str(export.SuperIndex),
                    'outer_index': str(export.OuterIndex),
                    'object_name_index': str(export.ObjectName),
                    'serial_size': int(getattr(export, 'SerialSize', 0) or 0),
                    'serial_offset': int(getattr(export, 'SerialOffset', 0) or 0),
                }
                
                # 尝试读取属性
                properties = []
                props_iter = None
                data_obj = getattr(export, 'Data', None)
                if data_obj is not None:
                    if hasattr(data_obj, 'Properties'):
                        props_iter = data_obj.Properties
                    elif hasattr(data_obj, 'GetProperties'):
                        props_iter = data_obj.GetProperties()

                if props_iter is None and hasattr(export, 'Properties'):
                    props_iter = export.Properties

                if props_iter is not None:
                    for prop in props_iter:
                        prop_dict = {
                            'name': str(getattr(prop, 'Name', '<Unknown>')),
                            'type': str(type(prop).__name__)
                        }

                        try:
                            if hasattr(prop, 'Value'):
                                prop_dict['value'] = self._extract_property_value(prop.Value)
                        except Exception:
                            prop_dict['value'] = '<无法提取>'

                        properties.append(prop_dict)
                
                export_data['properties'] = properties
                result['exports'].append(export_data)
            
            # 提取导入
            for imp in asset.Imports:
                result['imports'].append({
                    'name': str(imp.ObjectName),
                    'class_package': str(imp.ClassPackage),
                    'class_name': str(imp.ClassName),
                    'outer_index': str(getattr(imp, 'OuterIndex', 0)),
                })
            
            return result
            
        except Exception as e:
            import traceback
            return {
                'error': str(e),
                'traceback': traceback.format_exc()
            }
    
    def _extract_property_value(self, value):
        """提取属性值"""
        if value is None:
            return None
        
        # 基础类型
        if isinstance(value, (int, float, bool, str)):
            return value

        # .NET 数组
        try:
            import System
            if isinstance(value, System.Array):
                return [self._extract_property_value(v) for v in value]
        except Exception:
            pass

        # .NET 字典
        if hasattr(value, 'Keys') and hasattr(value, '__getitem__'):
            try:
                return {
                    self._extract_property_value(k): self._extract_property_value(value[k])
                    for k in value.Keys
                }
            except Exception:
                pass

        # 可迭代集合
        if hasattr(value, '__iter__') and not isinstance(value, (bytes, bytearray, dict)):
            try:
                return [self._extract_property_value(v) for v in list(value)]
            except Exception:
                pass
        
        # 尝试转换为字符串
        try:
            return str(value)
        except:
            return '<复杂对象>'
    
    def get_installation_guide(self) -> str:
        """获取安装指南"""
        return """
==========================================================================
UAsset C# 库集成方案
==========================================================================

方案 A：使用 FModel (推荐 - 最强大)
------------------------------------------
1. 下载 FModel: https://fmodel.app/download
2. 这是一个完整的 GUI 工具，功能最强大
3. 支持所有 UE 版本和 100+ 属性类型

方案 B：使用 UAssetGUI
------------------------------------------
1. 下载: https://github.com/atenfyr/UAssetGUI/releases
2. 基于 UAssetAPI，支持完整的属性系统
3. 可以导出为 JSON 格式

方案 C：通过 pythonnet 集成 (高级用户)
------------------------------------------
1. 安装 pythonnet:
   pip install pythonnet

2. 编译或下载 UAssetAPI.dll:
   git clone https://github.com/atenfyr/UAssetAPI
   cd UAssetAPI
   dotnet build -c Release

3. 在代码中使用:
   from utils.uasset_csharp_bridge import UAssetCSharpBridge
   
   bridge = UAssetCSharpBridge()
   result = bridge.parse_with_pythonnet(
       'path/to/file.uasset',
       'path/to/UAssetAPI.dll'
   )

方案 D：使用 CUE4Parse (最底层)
------------------------------------------
1. 这是 FModel 的核心库
2. 需要 C# 编程知识
3. 功能最全面但使用复杂度最高

==========================================================================
推荐流程：
1. 先使用 FModel 手动查看和验证文件
2. 如果需要批量处理，考虑方案C
3. 我们当前的 Python 实现适合快速预览和基础解析
==========================================================================
"""


def check_environment():
    """检查当前环境"""
    print("=== UAsset 解析环境检查 ===\n")
    
    # 检查 pythonnet
    try:
        import clr
        print("✓ pythonnet 已安装")
        try:
            import System
            print("  ✓ .NET Runtime 可用")
        except:
            print("  ✗ .NET Runtime 不可用")
    except ImportError:
        print("✗ pythonnet 未安装")
        print("  安装命令: pip install pythonnet\n")
    
    # 检查常见工具路径
    possible_paths = [
        r"C:\Program Files\FModel\FModel.exe",
        r"C:\Program Files (x86)\FModel\FModel.exe",
        os.path.expanduser("~/Downloads/FModel.exe"),
        os.path.expanduser("~/Downloads/UAssetGUI.exe"),
    ]
    
    print("\n检查 UE 资产工具:")
    found_any = False
    for path in possible_paths:
        if os.path.exists(path):
            print(f"  ✓ 找到: {path}")
            found_any = True
    
    if not found_any:
        print("  ✗ 未找到 FModel 或 UAssetGUI")
        print("  下载地址:")
        print("    - FModel: https://fmodel.app/download")
        print("    - UAssetGUI: https://github.com/atenfyr/UAssetGUI/releases")
    
    print("\n" + "="*50)


if __name__ == "__main__":
    bridge = UAssetCSharpBridge()
    print(bridge.get_installation_guide())
    print("\n")
    check_environment()


def get_default_uassetapi_dll_path() -> str:
    """Get the default UAssetAPI.dll path under taTools/libs."""
    base_dir = Path(__file__).resolve().parents[1]
    return str(base_dir / 'libs' / 'UAssetAPI.dll')
