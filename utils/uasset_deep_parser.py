"""
UAsset 深度解析器 - 解析 UProperty 和对象数据
支持解析 UE4/UE5 的属性系统
"""
import struct
from typing import Dict, List, Any, Tuple, Optional
from enum import IntEnum


class PropertyType(IntEnum):
    """UE 属性类型"""
    BYTE = 0
    INT = 1
    FLOAT = 2
    BOOL = 3
    STR = 4
    NAME = 5
    OBJECT = 6
    ARRAY = 7
    STRUCT = 8
    VECTOR = 9
    ROTATOR = 10
    TEXT = 11


class UAssetDeepParser:
    """深度解析 UAsset 文件，包括属性数据"""
    
    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0
        self.names = []
        self.imports = []
        self.exports = []
        
    def read_bytes(self, size: int) -> bytes:
        """读取指定字节数"""
        if self.pos + size > len(self.data):
            raise EOFError(f"尝试读取超出文件范围: pos={self.pos}, size={size}, total={len(self.data)}")
        result = self.data[self.pos:self.pos + size]
        self.pos += size
        return result
    
    def read_int32(self) -> int:
        """读取 32 位有符号整数"""
        return struct.unpack('<i', self.read_bytes(4))[0]
    
    def read_uint32(self) -> int:
        """读取 32 位无符号整数"""
        return struct.unpack('<I', self.read_bytes(4))[0]
    
    def read_int64(self) -> int:
        """读取 64 位有符号整数"""
        return struct.unpack('<q', self.read_bytes(8))[0]
    
    def read_uint64(self) -> int:
        """读取 64 位无符号整数"""
        return struct.unpack('<Q', self.read_bytes(8))[0]
    
    def read_float(self) -> float:
        """读取浮点数"""
        return struct.unpack('<f', self.read_bytes(4))[0]
    
    def read_double(self) -> float:
        """读取双精度浮点数"""
        return struct.unpack('<d', self.read_bytes(8))[0]
    
    def read_bool(self) -> bool:
        """读取布尔值"""
        return struct.unpack('<?', self.read_bytes(1))[0]
    
    def read_string(self) -> str:
        """读取字符串"""
        length = self.read_int32()
        
        if length < 0:
            # Unicode 字符串 (UTF-16LE)
            actual_length = -length
            string_bytes = self.read_bytes(actual_length * 2)
            try:
                return string_bytes.decode('utf-16le').rstrip('\x00')
            except:
                return f"<解码失败: {string_bytes.hex()[:40]}...>"
        elif length > 0:
            # ASCII 字符串
            string_bytes = self.read_bytes(length)
            try:
                return string_bytes.decode('ascii').rstrip('\x00')
            except:
                return f"<解码失败: {string_bytes.hex()[:40]}...>"
        else:
            return ""
    
    def read_name(self) -> Tuple[int, int]:
        """读取名称索引和实例编号"""
        name_index = self.read_int32()
        instance_number = self.read_int32()
        return name_index, instance_number
    
    def get_name(self, name_index: int, instance_number: int = 0) -> str:
        """根据索引获取名称"""
        if 0 <= name_index < len(self.names):
            name = self.names[name_index]
            if instance_number > 0:
                return f"{name}_{instance_number - 1}"
            return name
        return f"<未知名称 #{name_index}>"
    
    def parse_property_value(self, property_type: str, size: int) -> Any:
        """解析属性值"""
        start_pos = self.pos
        
        try:
            if property_type == "IntProperty":
                return self.read_int32()
            
            elif property_type == "FloatProperty":
                return self.read_float()
            
            elif property_type == "BoolProperty":
                # 布尔属性的值在类型名称后面
                return self.read_bool()
            
            elif property_type == "ByteProperty":
                # 读取枚举名称或字节值
                enum_name_idx, enum_instance = self.read_name()
                if enum_name_idx >= 0:
                    # 有枚举类型
                    enum_type = self.get_name(enum_name_idx, enum_instance)
                    value_idx, value_instance = self.read_name()
                    value = self.get_name(value_idx, value_instance)
                    return {"enum_type": enum_type, "value": value}
                else:
                    # 纯字节值
                    return struct.unpack('B', self.read_bytes(1))[0]
            
            elif property_type == "NameProperty":
                name_idx, instance = self.read_name()
                return self.get_name(name_idx, instance)
            
            elif property_type == "StrProperty":
                return self.read_string()
            
            elif property_type == "TextProperty":
                # Text 属性比较复杂
                flags = self.read_uint32()
                history_type = self.read_int8() if self.pos < len(self.data) else -1
                
                if history_type == 0:  # None
                    has_culture = self.read_bool()
                    text = self.read_string()
                    return {"text": text, "history_type": "None"}
                else:
                    return {"text": "<复杂文本>", "history_type": history_type}
            
            elif property_type == "ObjectProperty" or property_type == "SoftObjectProperty":
                # 对象引用
                object_index = self.read_int32()
                return {"object_index": object_index}
            
            elif property_type == "StructProperty":
                # 结构体属性
                struct_name_idx, struct_instance = self.read_name()
                struct_type = self.get_name(struct_name_idx, struct_instance)
                
                # 读取结构体 GUID（16字节）
                struct_guid = self.read_bytes(16).hex()
                
                # 读取结构体属性
                struct_data = self.parse_struct_data(struct_type, size - 16)
                return {
                    "struct_type": struct_type,
                    "guid": struct_guid,
                    "data": struct_data
                }
            
            elif property_type == "ArrayProperty":
                # 数组属性
                array_type_idx, array_instance = self.read_name()
                array_type = self.get_name(array_type_idx, array_instance)
                
                count = self.read_int32()
                items = []
                
                for i in range(min(count, 100)):  # 限制最多读取100个元素
                    try:
                        item = self.parse_property_value(array_type, 0)
                        items.append(item)
                    except:
                        items.append(f"<读取失败 #{i}>")
                        break
                
                return {
                    "array_type": array_type,
                    "count": count,
                    "items": items if count <= 100 else items + ["...(更多元素)"]
                }
            
            elif property_type == "MapProperty":
                # Map 属性
                key_type_idx, _ = self.read_name()
                value_type_idx, _ = self.read_name()
                
                key_type = self.get_name(key_type_idx)
                value_type = self.get_name(value_type_idx)
                
                # 跳过一些元数据
                self.read_bytes(5)
                
                count = self.read_int32()
                items = {}
                
                for i in range(min(count, 50)):  # 限制最多读取50个键值对
                    try:
                        key = self.parse_property_value(key_type, 0)
                        value = self.parse_property_value(value_type, 0)
                        items[str(key)] = value
                    except:
                        items[f"<键{i}>"] = "<读取失败>"
                        break
                
                return {
                    "key_type": key_type,
                    "value_type": value_type,
                    "count": count,
                    "items": items
                }
            
            else:
                # 未知类型，读取原始字节
                remaining = size - (self.pos - start_pos)
                if remaining > 0 and remaining < 10000:
                    raw_data = self.read_bytes(remaining)
                    return {"raw_hex": raw_data.hex()[:200]}
                else:
                    return {"type": property_type, "size": size}
        
        except Exception as e:
            # 发生错误时返回错误信息
            return {"error": str(e), "type": property_type}
    
    def read_int8(self) -> int:
        """读取 8 位有符号整数"""
        return struct.unpack('<b', self.read_bytes(1))[0]
    
    def parse_struct_data(self, struct_type: str, size: int) -> Any:
        """解析结构体数据"""
        start_pos = self.pos
        
        # 特殊处理已知的结构体类型
        if struct_type == "Vector":
            return {
                "x": self.read_float(),
                "y": self.read_float(),
                "z": self.read_float()
            }
        
        elif struct_type == "Rotator":
            return {
                "pitch": self.read_float(),
                "yaw": self.read_float(),
                "roll": self.read_float()
            }
        
        elif struct_type == "Transform":
            return {
                "rotation": {"x": self.read_float(), "y": self.read_float(), "z": self.read_float(), "w": self.read_float()},
                "translation": {"x": self.read_float(), "y": self.read_float(), "z": self.read_float()},
                "scale": {"x": self.read_float(), "y": self.read_float(), "z": self.read_float()}
            }
        
        elif struct_type == "LinearColor" or struct_type == "Color":
            return {
                "r": self.read_float(),
                "g": self.read_float(),
                "b": self.read_float(),
                "a": self.read_float()
            }
        
        elif struct_type == "Guid":
            return self.read_bytes(16).hex()
        
        else:
            # 通用结构体，尝试解析属性
            properties = {}
            while self.pos - start_pos < size:
                try:
                    prop = self.read_property()
                    if prop is None:
                        break
                    properties[prop['name']] = prop['value']
                except:
                    break
            
            if not properties:
                # 如果无法解析属性，返回原始数据
                remaining = size - (self.pos - start_pos)
                if remaining > 0:
                    self.pos = start_pos
                    raw_data = self.read_bytes(min(remaining, 64))
                    return {"raw_hex": raw_data.hex()}
            
            return properties
    
    def read_property(self) -> Optional[Dict[str, Any]]:
        """读取一个属性"""
        # 读取属性名称
        name_idx, name_instance = self.read_name()
        property_name = self.get_name(name_idx, name_instance)
        
        # 检查是否到达属性列表末尾
        if property_name == "None" or name_idx < 0:
            return None
        
        # 读取属性类型
        type_idx, type_instance = self.read_name()
        property_type = self.get_name(type_idx, type_instance)
        
        # 读取属性大小
        size = self.read_uint64()
        
        # 读取数组索引
        array_index = self.read_int32()
        
        # 对于 BoolProperty，布尔值存储在这里
        bool_value = None
        if property_type == "BoolProperty":
            bool_value = self.read_bool()
        
        # 读取属性值
        value = self.parse_property_value(property_type, int(size))
        
        # 如果是布尔属性，使用之前读取的值
        if property_type == "BoolProperty" and bool_value is not None:
            value = bool_value
        
        return {
            "name": property_name,
            "type": property_type,
            "size": size,
            "array_index": array_index,
            "value": value
        }
    
    def parse_object_properties(self, offset: int, size: int) -> List[Dict[str, Any]]:
        """解析对象的所有属性"""
        if offset >= len(self.data) or offset < 0:
            return []
        
        self.pos = offset
        properties = []
        bytes_read = 0
        
        while bytes_read < size:
            try:
                start = self.pos
                prop = self.read_property()
                
                if prop is None:
                    break
                
                properties.append(prop)
                bytes_read = self.pos - offset
                
                # 防止死循环
                if self.pos == start:
                    break
                    
            except Exception as e:
                properties.append({
                    "name": f"<解析错误>",
                    "error": str(e),
                    "offset": self.pos
                })
                break
        
        return properties
