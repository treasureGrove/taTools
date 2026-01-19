"""
改进的 UAsset 头部解析器 - 基于实际文件结构分析
"""
import struct


def parse_uasset_header_v2(data: bytes) -> dict:
    """
    改进的 UAsset 头部解析
    基于实际UE 4.14文件的结构分析
    """
    if len(data) < 4:
        return {'error': '文件太小'}
    
    # 读取文件标识
    signature = struct.unpack('<I', data[0:4])[0]
    
    header = {
        'signature': f'0x{signature:08X}',
        'is_valid_uasset': signature == 0x9E2A83C1,
    }
    
    if not header['is_valid_uasset']:
        return header
    
    try:
        # 固定偏移量读取关键信息
        legacy_version = struct.unpack('<i', data[4:8])[0]
        legacy_ue3_version = struct.unpack('<I', data[8:12])[0]
        file_version_ue4 = struct.unpack('<I', data[12:16])[0]
        file_version_licensee = struct.unpack('<I', data[16:20])[0]
        
        header['legacy_version'] = legacy_version
        header['legacy_ue3_version'] = legacy_ue3_version  
        header['file_version_ue4'] = file_version_ue4
        header['file_version_licensee'] = file_version_licensee
        
        # UE版本映射
        ue_version_map = {
            434: 'UE 4.14',
            504: 'UE 4.25',
            505: 'UE 4.26',
            506: 'UE 4.27',
            516: 'UE 5.0',
            517: 'UE 5.1',
            518: 'UE 5.2',
        }
        header['unreal_engine_version'] = ue_version_map.get(file_version_ue4, f'未知 ({file_version_ue4})')
        
        # 读取包名（从偏移 32 开始）
        offset = 32
        name_length = struct.unpack('<i', data[offset:offset+4])[0]
        offset += 4
        
        if name_length < 0:
            actual_length = -name_length
            string_size = actual_length * 2
            package_name = data[offset:offset + string_size].decode('utf-16le').rstrip('\x00')
            offset += string_size
        elif name_length > 0:
            package_name = data[offset:offset + name_length].decode('ascii').rstrip('\x00')
            offset += name_length
        else:
            package_name = '<空>'
        
        header['package_name'] = package_name
        
        # 读取表信息（UE 4.14 通常在偏移 40）
        # Name Count 和 Name Offset
        name_count = struct.unpack('<I', data[40:44])[0]
        name_offset = struct.unpack('<I', data[44:48])[0]
        
        header['name_count'] = name_count
        header['name_offset'] = name_offset
        
        # Export Count 和 Export Offset  
        export_count = struct.unpack('<I', data[48:52])[0]
        export_offset = struct.unpack('<I', data[52:56])[0]
        
        header['export_count'] = export_count
        header['export_offset'] = export_offset
        
        # Import Count 和 Import Offset
        import_count = struct.unpack('<I', data[56:60])[0]
        import_offset = struct.unpack('<I', data[60:64])[0]
        
        header['import_count'] = import_count
        header['import_offset'] = import_offset
        
        return header
        
    except Exception as e:
        header['parse_error'] = str(e)
        return header


if __name__ == "__main__":
    # 测试
    test_file = r"E:/ProjectGithub/ShaderUE/Impromptu Fire Propagation/Impromptu Fire Propagation/ImpromptuFire/StarterContent/Shapes/Shape_Wedge_B.uasset"
    
    with open(test_file, 'rb') as f:
        data = f.read()
    
    header = parse_uasset_header_v2(data)
    
    print("改进的头部解析结果:")
    print("="*60)
    for key, value in header.items():
        print(f"  {key}: {value}")
