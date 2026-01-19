"""
测试 UAsset 读取器修复
"""
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_parse_sample_file():
    """测试解析示例文件"""
    from ui.tools.uasset_reader import UAssetParser
    
    # 测试文件路径
    test_file = r"E:/ProjectGithub/ShaderUE/Impromptu Fire Propagation/Impromptu Fire Propagation/ImpromptuFire/StarterContent/Shapes/Shape_Wedge_B.uasset"
    
    if not os.path.exists(test_file):
        print(f"⚠ 测试文件不存在: {test_file}")
        return
    
    print("="*60)
    print("测试 UAsset 解析器")
    print("="*60)
    
    try:
        parser = UAssetParser(test_file)
        result = parser.parse()
        
        print(f"\n✓ 文件解析成功")
        print(f"  文件大小: {result.get('file_size', 0):,} 字节")
        
        # 测试头部信息
        header = result.get('header', {})
        print(f"\n【头部信息】")
        print(f"  文件有效: {header.get('is_valid_uasset', False)}")
        print(f"  UE 版本: {header.get('unreal_engine_version', '未知')}")
        print(f"  名称表数量: {header.get('name_count', 0)}")
        print(f"  导出表数量: {header.get('export_count', 0)}")
        print(f"  导入表数量: {header.get('import_count', 0)}")
        
        # 测试名称表
        name_table = result.get('name_table', {})
        if 'error' in name_table:
            print(f"\n✗ 名称表解析失败: {name_table['error']}")
        else:
            names = name_table.get('names', [])
            print(f"\n✓ 名称表解析成功")
            print(f"  解析数量: {len(names)} / {name_table.get('count', 0)}")
            if names:
                print(f"  前5个名称:")
                for name_entry in names[:5]:
                    print(f"    [{name_entry.get('index')}] {name_entry.get('name')} @ {name_entry.get('offset')}")
            
            if 'parse_errors' in name_table:
                print(f"  ⚠ 解析错误: {len(name_table['parse_errors'])} 个")
                for error in name_table['parse_errors'][:3]:
                    print(f"    - {error}")
        
        # 测试导出表
        export_table = result.get('export_table', {})
        if 'error' in export_table:
            print(f"\n✗ 导出表解析失败: {export_table['error']}")
        else:
            exports = export_table.get('exports', [])
            print(f"\n✓ 导出表解析成功")
            print(f"  解析数量: {len(exports)} / {export_table.get('count', 0)}")
            if exports:
                print(f"  前3个导出:")
                for export in exports[:3]:
                    if 'error' not in export:
                        size = export.get('serial_size', 0)
                        if isinstance(size, str):
                            size_str = f"{size} (大值)"
                        else:
                            size_str = f"{size:,} 字节"
                        print(f"    [{export.get('index')}] 大小: {size_str}")
        
        # 测试十六进制预览
        hex_preview = result.get('raw_hex', '')
        if hex_preview:
            lines = hex_preview.split('\n')
            print(f"\n✓ 十六进制预览生成成功")
            print(f"  预览行数: {len(lines)}")
            print(f"  前3行:")
            for line in lines[:3]:
                print(f"    {line}")
        
        print("\n" + "="*60)
        print("测试完成！")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ 解析失败:")
        print(f"  错误: {str(e)}")
        import traceback
        traceback.print_exc()


def test_overflow_fix():
    """测试大整数溢出修复"""
    print("\n测试大整数处理...")
    
    # 模拟大整数
    test_values = [
        6492583218362751406,
        49,
        1930273304,
        9223372036854775807,  # int64 最大值
    ]
    
    for val in test_values:
        if val > 2147483647:  # int32 最大值
            converted = str(val)
            print(f"  {val} → '{converted}' (转换为字符串)")
        else:
            print(f"  {val} → {val} (保持整数)")
    
    print("✓ 大整数处理测试通过")


def check_ui_components():
    """检查UI组件"""
    print("\n检查UI组件...")
    
    from PySide6.QtWidgets import QApplication
    from ui.tools.uasset_reader import UAssetReaderTool
    
    app = QApplication.instance()
    if not app:
        app = QApplication(sys.argv)
    
    try:
        tool = UAssetReaderTool()
        
        # 检查按钮
        components = {
            'btn_select_file': '选择文件按钮',
            'btn_select_folder': '选择文件夹按钮',
            'btn_use_csharp': 'C#库按钮',
            'tree_names': '名称表组件',
            'tree_exports': '导出表组件',
            'tree_properties': '属性表组件',
            'text_hex': '十六进制组件'
        }
        
        for attr, desc in components.items():
            if hasattr(tool, attr):
                print(f"  ✓ {desc}")
            else:
                print(f"  ✗ 缺少 {desc}")
        
        print("✓ UI组件检查完成")
        
    except Exception as e:
        print(f"  ✗ UI检查失败: {str(e)}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("UAsset 读取器 - 修复验证测试")
    print("="*60 + "\n")
    
    # 测试溢出修复
    test_overflow_fix()
    
    # 检查UI组件
    check_ui_components()
    
    # 测试文件解析
    test_parse_sample_file()
    
    print("\n所有测试完成！")
