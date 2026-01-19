"""
UAssetAPI 测试脚本
使用 pythonnet 调用 C# 库解析 .uasset 文件
"""
import sys
import os
from pathlib import Path

def test_uasset_api():
    """测试 UAssetAPI 集成"""
    
    # 检查 DLL 是否存在
    libs_path = Path(__file__).parent / 'libs'
    dll_path = libs_path / 'UAssetAPI.dll'
    
    print("=" * 60)
    print("UAssetAPI 测试")
    print("=" * 60)
    
    if not dll_path.exists():
        print(f"\n❌ 找不到 UAssetAPI.dll")
        print(f"预期位置: {dll_path}")
        print("\n请手动下载:")
        print("1. 访问: https://github.com/atenfyr/UAssetAPI/releases")
        print("2. 下载 UAssetAPI.dll")
        print("3. 保存到: libs/UAssetAPI.dll")
        return False
    
    try:
        # 导入 pythonnet
        import clr
        print("✓ pythonnet 导入成功")
        
        # 加载 DLL
        clr.AddReference(str(dll_path))
        print(f"✓ 加载 DLL: {dll_path}")
        
        # 导入命名空间
        from UAssetAPI import UAsset
        from UAssetAPI.UnrealTypes import EngineVersion
        print("✓ C# 命名空间导入成功")
        
        # 测试文件
        test_file = r"E:/ProjectGithub/ShaderUE/Impromptu Fire Propagation/Impromptu Fire Propagation/ImpromptuFire/StarterContent/Shapes/Shape_Wedge_B.uasset"
        
        if not os.path.exists(test_file):
            print(f"\n⚠ 测试文件不存在: {test_file}")
            print("请修改路径后重试")
            return True  # DLL 可用，只是测试文件不存在
        
        print(f"\n正在解析: {Path(test_file).name}")
        
        # 读取文件
        asset = UAsset(test_file, EngineVersion.VER_UE4_14)
        
        print("\n" + "=" * 60)
        print("解析成功！")
        print("=" * 60)
        
        # 显示基本信息
        print(f"\n包名: {asset.PackageName}")
        print(f"引擎版本: {asset.FileVersionUE}")
        print(f"许可版本: {asset.FileVersionLicenseeUE}")
        
        # 名称表
        print(f"\n名称数量: {len(asset.NameMap)}")
        if len(asset.NameMap) > 0:
            print("前 10 个名称:")
            for i in range(min(10, len(asset.NameMap))):
                print(f"  [{i:3d}] {asset.NameMap[i]}")
        
        # 导出表
        print(f"\n导出数量: {len(asset.Exports)}")
        if len(asset.Exports) > 0:
            print("导出列表:")
            for i, export in enumerate(asset.Exports[:5]):
                print(f"  [{i}] {export.ObjectName}")
                try:
                    if hasattr(export, 'Data') and export.Data:
                        print(f"      类型: {type(export.Data).__name__}")
                except:
                    pass
        
        # 导入表
        print(f"\n导入数量: {len(asset.Imports)}")
        
        print("\n" + "=" * 60)
        print("✅ 所有测试通过！UAssetAPI 工作正常")
        print("=" * 60)
        return True
        
    except ImportError as e:
        print(f"\n❌ 导入错误: {e}")
        print("\n请确保 pythonnet 已安装:")
        print("  pip install pythonnet")
        return False
        
    except Exception as e:
        print(f"\n❌ 运行错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_uasset_api()
    sys.exit(0 if success else 1)
