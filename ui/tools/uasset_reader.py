from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QPushButton, QTextEdit, QFileDialog,
                                QTreeWidget, QTreeWidgetItem, QGroupBox,
                                QProgressBar, QMessageBox, QSplitter, QTabWidget)
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QFont, QColor
from pathlib import Path
from typing import Dict, Optional
import struct
import os
import json
from .miku_tool_style import MIKU_TOOL_STYLE
from utils.uasset_deep_parser import UAssetDeepParser


# UE版本号映射表（部分常见版本）
UE_VERSION_MAP = {
    434: 'UE 4.14',
    504: 'UE 4.25',
    505: 'UE 4.26',
    506: 'UE 4.27',
    516: 'UE 5.0',
    517: 'UE 5.1',
    518: 'UE 5.2',
    519: 'UE 5.3',
    520: 'UE 5.4',
    522: 'UE 5.5',
    523: 'UE 5.6',
    524: 'UE 5.7',
}


class UAssetParserThread(QThread):
    """UAsset 文件解析线程"""
    finished = Signal(dict)
    error = Signal(str)
    progress = Signal(int)
    
    def __init__(self, file_path, base_path=None, prefer_csharp: bool = False, force_csharp: bool = False, dll_path: Optional[str] = None):
        super().__init__()
        self.file_path = file_path
        self.base_path = base_path
        self.prefer_csharp = prefer_csharp
        self.force_csharp = force_csharp
        self.dll_path = dll_path
    
    def run(self):
        try:
            parser = UAssetParser(
                self.file_path,
                self.base_path,
                prefer_csharp=self.prefer_csharp,
                force_csharp=self.force_csharp,
                dll_path=self.dll_path,
            )
            result = parser.parse()
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class UAssetParser:
    """UE5 UAsset 文件解析器"""
    
    # UE5 文件标识
    UNREAL_SIGNATURE = 0x9E2A83C1
    
    def __init__(self, file_path, base_path=None, prefer_csharp: bool = False, force_csharp: bool = False, dll_path: Optional[str] = None):
        self.file_path = file_path
        self.base_path = base_path  # 用于计算相对路径
        self.prefer_csharp = prefer_csharp
        self.force_csharp = force_csharp
        self.dll_path = dll_path
        self.data = None
        self.name_map = []
        
    def parse(self):
        """解析 uasset 文件"""
        with open(self.file_path, 'rb') as f:
            self.data = f.read()
        self.name_map_type = None
        
        # 计算相对路径
        relative_path = self.file_path
        if self.base_path:
            try:
                relative_path = str(Path(self.file_path).relative_to(Path(self.base_path)))
            except ValueError:
                relative_path = self.file_path
        
        # 解析完整文件结构
        header_info = self._parse_header_full()
        
        result = {
            'file_path': self.file_path,
            'relative_path': relative_path,
            'file_size': len(self.data),
            'header': header_info,
            'raw_hex': self._get_hex_preview(4096),  # 前4KB的十六进制预览
        }
        
        # 尝试解析深层结构
        if header_info.get('is_valid_uasset'):
            try:
                result['name_table'] = self._parse_name_table(header_info)
                self.name_map = [entry.get('name', '') for entry in result['name_table'].get('names', [])]
                result['asset_type_hint'] = self._guess_asset_type()
                
                # 优先尝试使用 C# 解析器获取更完整的 UProperty
                properties_data = None
                csharp_error_message = None
                if self.prefer_csharp:
                    csharp_result = self._parse_properties_with_csharp()
                    if csharp_result and 'error' not in csharp_result:
                        properties_data = self._convert_csharp_properties(csharp_result)
                        result['properties_source'] = 'UAssetAPI'
                    elif self.force_csharp and csharp_result:
                        properties_data = {
                            'error': f"C# 解析失败: {csharp_result.get('error', 'Unknown error')}"
                        }
                        result['properties_source'] = 'UAssetAPI (failed)'
                    else:
                        if csharp_result and 'error' in csharp_result:
                            csharp_error_message = csharp_result.get('error')
                            result['csharp_error'] = csharp_error_message
                
                if properties_data is None:
                    # 使用内置深度解析器解析属性数据
                    properties_data = self._parse_object_properties(header_info)
                    result['properties_source'] = result.get('properties_source', 'Python (fallback)')
                    if csharp_error_message:
                        properties_data['warning'] = f"C# 解析不可用，已回退到内置解析器: {csharp_error_message}"

                result['properties'] = properties_data
            except Exception as e:
                result['deep_parse_error'] = str(e)
        
        return result

    def _parse_properties_with_csharp(self) -> Optional[Dict]:
        """使用 C# 库解析属性数据（UAssetAPI）。"""
        try:
            from utils.uasset_csharp_bridge import UAssetCSharpBridge, get_default_uassetapi_dll_path
        except Exception as e:
            return {'error': f'无法加载 C# 解析器: {e}'}

        dll_path = self.dll_path or os.environ.get('UASSETAPI_DLL') or get_default_uassetapi_dll_path()
        bridge = UAssetCSharpBridge()
        return bridge.parse_with_pythonnet(self.file_path, dll_path)

    def _convert_csharp_properties(self, csharp_result: Dict) -> Dict:
        """将 C# 解析结果转换为 UI 需要的结构。"""
        objects = []
        exports = csharp_result.get('exports', [])
        for i, export in enumerate(exports):
            objects.append({
                'index': i,
                'name': export.get('name', f'Export_{i}'),
                'size': export.get('serial_size', 0),
                'properties': export.get('properties', []),
            })

        return {
            'object_count': len(objects),
            'objects': objects,
            'source': 'UAssetAPI',
        }

    def _parse_header(self):
        """Back-compat wrapper for header."""
        header_info = self._parse_header_full()
        return {k: v for k, v in header_info.items() if not k.endswith('_offset') and not k.endswith('_count')}

    def _parse_header_full(self):
        """Parse uasset header (supports legacy/UE5 layouts)."""
        if len(self.data) < 4:
            return {'error': '文件太小，无法解析'}

        signature = struct.unpack('<I', self.data[0:4])[0]
        header = {
            'signature': f'0x{signature:08X}',
            'is_valid_uasset': signature == self.UNREAL_SIGNATURE,
        }
        if not header['is_valid_uasset']:
            header['error'] = '不是有效的 UE UAsset 文件'
            return header

        try:
            offset = 4
            if len(self.data) >= offset + 4:
                legacy_version = struct.unpack('<i', self.data[offset:offset+4])[0]
                header['legacy_version'] = legacy_version
                offset += 4

            if len(self.data) >= offset + 8:
                legacy_ue3_version = struct.unpack('<I', self.data[offset:offset+4])[0]
                file_version_ue4 = struct.unpack('<I', self.data[offset+4:offset+8])[0]
                header['legacy_ue3_version'] = legacy_ue3_version
                header['file_version_ue4'] = file_version_ue4
                header['unreal_engine_version'] = UE_VERSION_MAP.get(file_version_ue4, f'未知 (版本号: {file_version_ue4})')
                offset += 8

            if len(self.data) >= offset + 4:
                file_version_licensee = struct.unpack('<I', self.data[offset:offset+4])[0]
                header['file_version_licensee'] = file_version_licensee
                offset += 4

            if len(self.data) >= offset + 8:
                base_offset = offset
                total_header_size = struct.unpack('<I', self.data[offset:offset+4])[0]
                folder_name_length = struct.unpack('<i', self.data[offset+4:offset+8])[0]
                use_alt_layout = False
                if abs(folder_name_length) > 100000 or (total_header_size == 0 and folder_name_length > 1024):
                    if len(self.data) >= offset + 12:
                        custom_version_count = total_header_size
                        total_header_size = struct.unpack('<I', self.data[offset+4:offset+8])[0]
                        folder_name_length = struct.unpack('<i', self.data[offset+8:offset+12])[0]
                        header['custom_version_count'] = custom_version_count
                        offset = base_offset + 12
                        use_alt_layout = True
                if not use_alt_layout:
                    offset = base_offset + 8

                header['total_header_size'] = total_header_size
                header['package_name_length'] = folder_name_length

                remaining = len(self.data) - offset
                if folder_name_length > remaining:
                    header['warning'] = f'包名长度异常({folder_name_length})，超出文件范围，使用启发式查找'
                    table_info = self._find_table_offsets(
                        search_start=base_offset,
                        search_size=4096,
                        name_count_hint=header.get('name_count', 0),
                        export_count_hint=header.get('export_count', 0),
                        import_count_hint=header.get('import_count', 0),
                    )
                    if table_info:
                        header.update(table_info)
                    return header

                if folder_name_length < 0 and -folder_name_length < 100000:
                    actual_length = -folder_name_length
                    header['package_name_type'] = 'Unicode (UTF-16)'
                    string_size = actual_length * 2
                    if len(self.data) >= offset + string_size:
                        try:
                            package_name = self.data[offset:offset + string_size].decode('utf-16le').rstrip('\x00')
                            header['package_name'] = package_name if package_name else '<空>'
                        except Exception as e:
                            header['package_name'] = f'<解码失败: {e}>'
                            header['package_name_raw'] = self.data[offset:offset + min(string_size, 64)].hex()
                elif folder_name_length > 0 and folder_name_length < 100000:
                    header['package_name_type'] = 'ASCII'
                    if len(self.data) >= offset + folder_name_length:
                        try:
                            package_name = self.data[offset:offset + folder_name_length].decode('ascii').rstrip('\x00')
                            header['package_name'] = package_name if package_name else '<空>'
                        except Exception as e:
                            header['package_name'] = f'<解码失败: {e}>'
                            header['package_name_raw'] = self.data[offset:offset + min(folder_name_length, 64)].hex()
                else:
                    if folder_name_length == 0:
                        header['package_name'] = '<空>'
                    else:
                        header['package_name'] = f'<长度异常: {folder_name_length}>'
                        header['package_name_type'] = '未知格式'

                if folder_name_length > 0 and folder_name_length < 100000:
                    offset += folder_name_length
                elif folder_name_length < 0 and -folder_name_length < 100000:
                    offset += (-folder_name_length) * 2
                else:
                    header['warning'] = f'包名长度异常({folder_name_length})，使用启发式查找'
                    table_info = self._find_table_offsets(
                        search_start=base_offset,
                        search_size=2048,
                        name_count_hint=header.get('name_count', 0),
                        export_count_hint=header.get('export_count', 0),
                        import_count_hint=header.get('import_count', 0),
                    )
                    if table_info:
                        header.update(table_info)
                        return header
                    header['error'] = 'Unable to locate name/export/import tables'
                    return header

                if len(self.data) >= offset + 4 and 'package_flags' not in header:
                    package_flags = struct.unpack('<I', self.data[offset:offset+4])[0]
                    header['package_flags'] = f'0x{package_flags:08X}'
                    offset += 4

                if len(self.data) >= offset + 8:
                    name_count = struct.unpack('<I', self.data[offset:offset+4])[0]
                    name_offset = struct.unpack('<I', self.data[offset+4:offset+8])[0]
                    header['name_count'] = name_count
                    header['name_offset'] = name_offset
                    offset += 8

                if len(self.data) >= offset + 8:
                    export_count = struct.unpack('<I', self.data[offset:offset+4])[0]
                    export_offset = struct.unpack('<I', self.data[offset+4:offset+8])[0]
                    header['export_count'] = export_count
                    header['export_offset'] = export_offset
                    offset += 8

                if len(self.data) >= offset + 8:
                    import_count = struct.unpack('<I', self.data[offset:offset+4])[0]
                    import_offset = struct.unpack('<I', self.data[offset+4:offset+8])[0]
                    header['import_count'] = import_count
                    header['import_offset'] = import_offset
                    offset += 8

                # Fix name table count and offsets
                name_offset = header.get('name_offset', 0)
                name_count = header.get('name_count', 0)
                if name_offset and name_offset < len(self.data):
                    scan_count, scan_end = self._scan_name_table_end(name_offset, limit=50000)
                    if scan_count > name_count:
                        header['name_count'] = scan_count
                    if (not header.get('import_offset') or header.get('import_offset') >= len(self.data)) and scan_end:
                        if self.name_map_type == 'legacy':
                            header['import_offset'] = scan_end
                        else:
                            header['import_offset'] = self._align4(scan_end)
                if header.get('import_offset') and header.get('import_count') and (not header.get('export_offset') or header.get('export_offset') >= len(self.data)):
                    export_base = header['import_offset'] + header['import_count'] * 28
                    header['export_offset'] = export_base if self.name_map_type == 'legacy' else self._align4(export_base)

                if not self._tables_look_valid(header):
                    table_info = self._find_table_offsets(
                        search_start=base_offset,
                        search_size=4096,
                        name_count_hint=header.get('name_count', 0),
                        export_count_hint=header.get('export_count', 0),
                        import_count_hint=header.get('import_count', 0),
                    )
                    if table_info:
                        header.update(table_info)
                        header['warning'] = '头部表信息异常，已启发式修正'

        except Exception as e:
            header['parse_error'] = str(e)

        return header

    def _read_string(self, offset):
        if offset >= len(self.data) - 4:
            return None, offset
        length = struct.unpack('<i', self.data[offset:offset+4])[0]
        offset += 4
        if length < 0:
            actual_length = -length
            string_size = actual_length * 2
            if offset + string_size > len(self.data):
                return None, offset
            try:
                string = self.data[offset:offset + string_size].decode('utf-16le').rstrip('\x00')
                return string, offset + string_size
            except Exception:
                return None, offset + string_size
        if length > 0:
            if offset + length > len(self.data):
                return None, offset
            try:
                string = self.data[offset:offset + length].decode('ascii').rstrip('\x00')
                return string, offset + length
            except Exception:
                return None, offset + length
        return '', offset

    def _align4(self, value: int) -> int:
        return (value + 3) & ~3

    def _try_read_name_entry_legacy(self, offset: int):
        if offset + 4 > len(self.data):
            return None
        length = struct.unpack('<i', self.data[offset:offset+4])[0]
        if length == 0 or abs(length) > 1024:
            return None
        is_unicode = length < 0
        actual_length = -length if is_unicode else length
        string_size = actual_length * 2 if is_unicode else actual_length
        end = offset + 4 + string_size
        if end > len(self.data):
            return None
        try:
            raw = self.data[offset+4:end]
            if is_unicode:
                name = raw.decode('utf-16le').rstrip('\x00')
            else:
                name = raw.decode('ascii').rstrip('\x00')
        except Exception:
            return None
        return name, end

    def _try_read_name_entry_ue5(self, offset: int):
        if offset + 2 > len(self.data):
            return None
        header = struct.unpack('<H', self.data[offset:offset+2])[0]
        is_wide = header & 1
        length = header >> 1
        if length == 0 or length > 1024:
            return None
        string_size = length * 2 if is_wide else length
        end = offset + 2 + string_size
        if end > len(self.data):
            return None
        try:
            raw = self.data[offset+2:end]
            if is_wide:
                name = raw.decode('utf-16le')
            else:
                name = raw.decode('ascii')
        except Exception:
            return None
        return name, end

    def _guess_name_map_type(self, offset: int):
        if self._try_read_name_entry_legacy(offset):
            return 'legacy'
        if self._try_read_name_entry_ue5(offset):
            return 'ue5'
        return 'legacy'

    def _read_name_entry(self, offset: int):
        if self.name_map_type is None:
            self.name_map_type = self._guess_name_map_type(offset)
        if self.name_map_type == 'ue5':
            return self._try_read_name_entry_ue5(offset)
        return self._try_read_name_entry_legacy(offset)

    def _is_name_entry_at(self, offset: int) -> bool:
        if self.name_map_type == 'ue5':
            return self._try_read_name_entry_ue5(offset) is not None
        return self._try_read_name_entry_legacy(offset) is not None

    def _probe_name_entries(self, offset: int) -> str:
        for kind in ('legacy', 'ue5'):
            pos = offset
            ok = True
            for _ in range(3):
                entry = self._try_read_name_entry_legacy(pos) if kind == 'legacy' else self._try_read_name_entry_ue5(pos)
                if entry is None:
                    ok = False
                    break
                _, new_offset = entry
                if kind == 'legacy':
                    candidate = new_offset
                else:
                    candidate = self._align4(new_offset)
                if self._is_name_entry_at(candidate):
                    pos = candidate
                elif self._is_name_entry_at(candidate + 4):
                    pos = candidate + 4
                else:
                    ok = False
                    break
            if ok:
                return kind
        return ''

    def _scan_name_table_end(self, name_offset: int, limit: int = 50000):
        if self.name_map_type is None:
            self.name_map_type = self._guess_name_map_type(name_offset)
        count = 0
        offset = name_offset
        for _ in range(limit):
            entry = self._read_name_entry(offset)
            if entry is None:
                break
            _, new_offset = entry
            count += 1
            if self.name_map_type == 'legacy':
                candidate = new_offset
            else:
                candidate = self._align4(new_offset)
            if self._is_name_entry_at(candidate):
                offset = candidate
            elif self._is_name_entry_at(candidate + 4):
                offset = candidate + 4
            else:
                break
        return count, offset

    def _read_name_entries(self, name_offset: int, name_count: int, limit: int):
        names = []
        errors = []
        offset = name_offset
        for i in range(min(name_count, limit)):
            if offset >= len(self.data) - 2:
                errors.append(f'Index {i}: reached end of file')
                break
            entry = self._read_name_entry(offset)
            if entry is None:
                errors.append(f'Index {i}: unable to read name entry')
                break
            name, new_offset = entry
            names.append({
                'index': i,
                'name': name if name else '<empty>',
                'offset': f'0x{offset:08X}',
            })
            if self.name_map_type == 'legacy':
                candidate = new_offset
            else:
                candidate = self._align4(new_offset)
            if self._is_name_entry_at(candidate):
                offset = candidate
            elif self._is_name_entry_at(candidate + 4):
                offset = candidate + 4
            else:
                break
        return names, errors

    def _guess_asset_type(self) -> str:
        """Best-effort asset type hint from name map."""
        type_candidates = [
            'Texture2D', 'Texture', 'Material', 'MaterialInstanceConstant',
            'Blueprint', 'StaticMesh', 'SkeletalMesh', 'NiagaraSystem',
            'NiagaraEmitter', 'ParticleSystem', 'SoundWave', 'SoundCue',
            'AnimSequence', 'AnimBlueprint', 'DataTable', 'WidgetBlueprint',
            'LevelSequence',
        ]
        for t in type_candidates:
            for name in self.name_map:
                if t in name:
                    return t
        return ''

    def _is_export_entry_valid(self, offset: int, name_count: int) -> bool:
        if offset + 44 > len(self.data):
            return False
        name_index = struct.unpack('<i', self.data[offset+16:offset+20])[0]
        if name_count and not (0 <= name_index < name_count):
            return False
        serial_size = struct.unpack('<Q', self.data[offset+28:offset+36])[0]
        serial_offset = struct.unpack('<Q', self.data[offset+36:offset+44])[0]
        if serial_offset >= len(self.data) or serial_size >= len(self.data):
            return False
        if serial_offset + serial_size > len(self.data):
            return False
        return True

    def _is_import_entry_valid(self, offset: int, name_count: int) -> bool:
        if offset + 24 > len(self.data):
            return False
        class_pkg_index = struct.unpack('<i', self.data[offset:offset+4])[0]
        class_name_index = struct.unpack('<i', self.data[offset+8:offset+12])[0]
        object_name_index = struct.unpack('<i', self.data[offset+20:offset+24])[0]
        if name_count:
            if not (0 <= class_pkg_index < name_count):
                return False
            if not (0 <= class_name_index < name_count):
                return False
            if not (0 <= object_name_index < name_count):
                return False
        return True

    def _tables_look_valid(self, header: Dict) -> bool:
        data_len = len(self.data)
        name_offset = header.get('name_offset')
        name_count = header.get('name_count')
        if not isinstance(name_offset, int) or name_offset <= 0 or name_offset >= data_len:
            return False
        if not isinstance(name_count, int) or name_count <= 0:
            return False
        if not self._probe_name_entries(name_offset):
            return False
        export_offset = header.get('export_offset')
        import_offset = header.get('import_offset')
        if isinstance(export_offset, int) and export_offset > 0:
            if not self._is_export_entry_valid(export_offset, name_count):
                return False
        if isinstance(import_offset, int) and import_offset > 0:
            if not self._is_import_entry_valid(import_offset, name_count):
                return False
        return True

    def _find_table_offsets(self, search_start: int, search_size: int, name_count_hint: int = 0, export_count_hint: int = 0, import_count_hint: int = 0):
        data_len = len(self.data)
        max_count = max(1, min(1_000_000, data_len // 4))
        best = None
        best_score = -1
        end = min(search_start + search_size, data_len - 8)

        for off in range(max(0, search_start), end, 4):
            try:
                name_count = struct.unpack('<I', self.data[off:off+4])[0]
                name_offset = struct.unpack('<I', self.data[off+4:off+8])[0]
            except Exception:
                continue

            if not (0 < name_count <= max_count):
                continue
            if not (0 < name_offset < data_len):
                continue

            name_kind = self._probe_name_entries(name_offset)
            if not name_kind:
                continue

            export_count = export_offset = import_count = import_offset = 0
            if off + 24 <= data_len:
                export_count = struct.unpack('<I', self.data[off+8:off+12])[0]
                export_offset = struct.unpack('<I', self.data[off+12:off+16])[0]
                import_count = struct.unpack('<I', self.data[off+16:off+20])[0]
                import_offset = struct.unpack('<I', self.data[off+20:off+24])[0]

            score = 0
            if export_offset and name_offset < export_offset:
                score += 1
            if import_offset and export_offset and export_offset < import_offset:
                score += 1
            if name_offset % 4 == 0:
                score += 1
            if export_count and export_count < 200000:
                score += 1
            if import_count and import_count < 200000:
                score += 1

            if score > best_score:
                best_score = score
                best = {
                    'name_count': name_count,
                    'name_offset': name_offset,
                    'export_count': export_count if export_count else None,
                    'export_offset': export_offset if export_offset else None,
                    'import_count': import_count if import_count else None,
                    'import_offset': import_offset if import_offset else None,
                    'found_tables_at': f'0x{off:08X}',
                    'name_map_type': name_kind,
                }

        if best:
            self.name_map_type = best.get('name_map_type')
            return best

        name_offset = self._scan_for_name_offset(search_start=search_start, search_size=200000)
        if name_offset is None:
            return None

        name_count = name_count_hint if 0 < name_count_hint < max_count else 0
        if not name_count:
            name_count = self._estimate_name_count(name_offset, limit=50000)

        export_count = export_count_hint if 0 < export_count_hint < max_count else 0
        import_count = import_count_hint if 0 < import_count_hint < max_count else 0

        export_offset = self._find_export_offset(export_count, name_count=name_count, min_offset=name_offset, import_count_hint=import_count) if export_count else None
        import_offset = self._find_import_offset(import_count, name_count=name_count, min_offset=name_offset) if import_count else None

        return {
            'name_count': name_count,
            'name_offset': name_offset,
            'export_count': export_count if export_count else None,
            'export_offset': export_offset,
            'import_count': import_count if import_count else None,
            'import_offset': import_offset,
            'found_tables_at': 'scan',
            'name_map_type': self.name_map_type,
        }

    def _scan_for_name_offset(self, search_start: int, search_size: int):
        data_len = len(self.data)
        end = min(search_start + search_size, data_len - 8)
        for off in range(max(0, search_start), end, 4):
            name_kind = self._probe_name_entries(off)
            if name_kind:
                self.name_map_type = name_kind
                return off
        return None

    def _estimate_name_count(self, name_offset: int, limit: int = 50000) -> int:
        count, _ = self._scan_name_table_end(name_offset, limit=limit)
        return count

    def _find_export_offset(self, export_count: int, name_count: int = 0, min_offset: int = 0, import_count_hint: int = 0) -> int:
        if not export_count or export_count > 200000:
            return None
        data_len = len(self.data)
        entry_size = 72
        max_scan = min(200000, data_len - entry_size)
        start = max(0, min_offset)
        for off in range(start, max_scan, 4):
            try:
                class_index = struct.unpack('<i', self.data[off:off+4])[0]
                serial_size = struct.unpack('<Q', self.data[off+28:off+36])[0]
                serial_offset = struct.unpack('<Q', self.data[off+36:off+44])[0]
                name_index = struct.unpack('<i', self.data[off+16:off+20])[0]
            except Exception:
                continue
            if name_count and (name_index < 0 or name_index >= name_count):
                continue
            if import_count_hint and export_count:
                max_ref = export_count + import_count_hint
                if class_index != 0 and abs(class_index) > max_ref:
                    continue
            if serial_offset >= data_len or serial_size >= data_len:
                continue
            if serial_offset + serial_size > data_len:
                continue
            return off
        return None

    def _find_import_offset(self, import_count: int, name_count: int = 0, min_offset: int = 0) -> int:
        if not import_count or import_count > 200000:
            return None
        data_len = len(self.data)
        entry_size = 28
        max_scan = min(200000, data_len - entry_size)
        start = max(0, min_offset)
        step = 1 if self.name_map_type == 'legacy' else 4
        for off in range(start, max_scan, step):
            try:
                class_pkg_index = struct.unpack('<i', self.data[off:off+4])[0]
                class_name_index = struct.unpack('<i', self.data[off+8:off+12])[0]
                object_name_index = struct.unpack('<i', self.data[off+20:off+24])[0]
            except Exception:
                continue
            if name_count:
                if not (0 <= class_pkg_index < name_count):
                    continue
                if not (0 <= class_name_index < name_count):
                    continue
                if not (0 <= object_name_index < name_count):
                    continue
            return off
        return None

    def _read_fname_at(self, offset: int):
        if offset + 8 > len(self.data):
            return None
        name_index = struct.unpack('<i', self.data[offset:offset+4])[0]
        instance = struct.unpack('<i', self.data[offset+4:offset+8])[0]
        return name_index, instance, offset + 8

    def _resolve_name(self, name_index: int, instance: int = 0) -> str:
        if 0 <= name_index < len(self.name_map):
            name = self.name_map[name_index]
            if instance > 0:
                return f"{name}_{instance - 1}"
            return name
        return f"<Name#{name_index}>"

    def _parse_name_table(self, header):
        name_count = header.get('name_count', 0)
        name_offset = header.get('name_offset', 0)
        if not name_count or not name_offset:
            return {'error': 'Name table missing', 'count': 0, 'parsed': 0, 'names': []}
        if name_offset >= len(self.data):
            return {'error': f'Invalid name table offset: {name_offset} >= {len(self.data)}', 'count': name_count, 'parsed': 0, 'names': []}
        names, errors = self._read_name_entries(name_offset, name_count, limit=200)
        result = {
            'count': name_count,
            'parsed': len(names),
            'names': names
        }
        if errors:
            result['parse_errors'] = errors
        return result

    def _parse_object_properties(self, header) -> Dict:
        try:
            deep_parser = UAssetDeepParser(self.data)
            name_count = header.get('name_count', 0)
            name_offset = header.get('name_offset', 0)
            if name_offset > 0 and name_count > 0 and name_offset < len(self.data):
                names, _ = self._read_name_entries(name_offset, name_count, limit=1000)
                deep_parser.names = [entry.get('name', '') for entry in names]

            export_count = header.get('export_count', 0)
            export_offset = header.get('export_offset', 0)
            objects = []
            if export_offset and export_count:
                offset = export_offset
                for i in range(min(export_count, 20)):
                    if offset + 72 > len(self.data):
                        break
                    deep_parser.pos = offset + 28
                    serial_size = deep_parser.read_uint64()
                    serial_offset = deep_parser.read_uint64()
                    name_info = self._read_fname_at(offset + 16)
                    if name_info:
                        object_name_idx, object_name_instance, _ = name_info
                        object_name = self._resolve_name(object_name_idx, object_name_instance)
                    else:
                        object_name = f'Export_{i}'
                    if serial_offset > 0 and serial_size > 0 and serial_offset < len(self.data):
                        properties = deep_parser.parse_object_properties(int(serial_offset), int(serial_size))
                        if properties:
                            objects.append({
                                'index': i,
                                'name': object_name,
                                'offset': serial_offset,
                                'size': serial_size,
                                'properties': properties
                            })
                    offset += 72

            return {
                'object_count': len(objects),
                'objects': objects
            }
        except Exception as e:
            return {'error': f'属性解析失败: {str(e)}'}

    def _get_hex_preview(self, size=4096):
        """获取文件前N字节的十六进制预览"""
        preview_size = min(size, len(self.data))
        hex_lines = [f"显示前 {preview_size} 字节 (共 {len(self.data):,} 字节)\n" + "="*80 + "\n"]
        
        for i in range(0, preview_size, 16):
            # 地址
            addr = f'{i:08X}'
            
            # 十六进制
            hex_bytes = self.data[i:i+16]
            hex_part = ' '.join(f'{b:02X}' for b in hex_bytes)
            
            # ASCII 显示
            ascii_part = ''.join(
                chr(b) if 32 <= b < 127 else '.' 
                for b in hex_bytes
            )
            
            hex_lines.append(f'{addr}  {hex_part:<48}  {ascii_part}')
        
        if len(self.data) > preview_size:
            hex_lines.append(f"\n... 省略剩余 {len(self.data) - preview_size:,} 字节 ...")
            
        return '\n'.join(hex_lines)


class UAssetReaderTool(QWidget):
    """UE5 UAsset 文件读取工具"""
    
    def __init__(self):
        super().__init__()
        self.current_file = None
        self.parser_thread = None
        self.prefer_csharp = False
        self._setup_ui()
        self.setStyleSheet(MIKU_TOOL_STYLE)
        
    def _setup_ui(self):
        """设置UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title = QLabel("🎮 UE5 UAsset 文件读取器")
        title.setFont(QFont("Microsoft YaHei UI", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 文件选择区域
        file_group = QGroupBox("文件选择")
        file_layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        self.btn_select_file = QPushButton("📁 选择 UAsset 文件")
        self.btn_select_file.setMinimumHeight(40)
        self.btn_select_file.clicked.connect(self._select_file)
        btn_layout.addWidget(self.btn_select_file)
        
        self.btn_select_folder = QPushButton("📂 批量扫描文件夹")
        self.btn_select_folder.setMinimumHeight(40)
        self.btn_select_folder.clicked.connect(self._select_folder)
        btn_layout.addWidget(self.btn_select_folder)
        
        self.btn_use_csharp = QPushButton("🔧 使用C#库解析")
        self.btn_use_csharp.setMinimumHeight(40)
        self.btn_use_csharp.setStyleSheet("QPushButton { background-color: #4CAF50; }")
        self.btn_use_csharp.setToolTip("使用 UAssetAPI/FModel 等C#库进行完整解析")
        self.btn_use_csharp.clicked.connect(self._use_csharp_parser)
        btn_layout.addWidget(self.btn_use_csharp)
        
        file_layout.addLayout(btn_layout)
        
        self.label_current_file = QLabel("未选择文件")
        self.label_current_file.setWordWrap(True)
        self.label_current_file.setStyleSheet("color: #666; padding: 10px;")
        file_layout.addWidget(self.label_current_file)
        
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 结果显示区域（使用选项卡）
        self.tab_widget = QTabWidget()
        
        # 基本信息标签页
        self.tree_info = QTreeWidget()
        self.tree_info.setHeaderLabels(['属性', '值'])
        self.tree_info.setAlternatingRowColors(True)
        self.tree_info.setColumnWidth(0, 250)
        self.tab_widget.addTab(self.tree_info, "📋 基本信息")
        
        # 名称表标签页
        self.tree_names = QTreeWidget()
        self.tree_names.setHeaderLabels(['索引', '名称', '偏移量'])
        self.tree_names.setAlternatingRowColors(True)
        self.tab_widget.addTab(self.tree_names, "📑 名称表")
        
        # 属性数据标签页（新增）
        self.tree_properties = QTreeWidget()
        self.tree_properties.setHeaderLabels(['对象/属性', '类型', '值'])
        self.tree_properties.setAlternatingRowColors(True)
        self.tree_properties.setColumnWidth(0, 250)
        self.tree_properties.setColumnWidth(1, 150)
        self.tab_widget.addTab(self.tree_properties, "🔧 UProperty 数据")
        
        # FModel JSON 查看器标签页（新增）
        self.text_fmodel = QTextEdit()
        self.text_fmodel.setReadOnly(True)
        self.text_fmodel.setFont(QFont("Consolas", 9))
        self.text_fmodel.setStyleSheet("QTextEdit { background-color: #1e1e1e; color: #d4d4d4; }")
        self.tab_widget.addTab(self.text_fmodel, "📖 FModel JSON")
        
        # 十六进制预览标签页
        self.text_hex = QTextEdit()
        self.text_hex.setReadOnly(True)
        self.text_hex.setFont(QFont("Consolas", 9))
        self.text_hex.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.text_hex.setStyleSheet("QTextEdit { background-color: #1e1e1e; color: #d4d4d4; }")
        self.tab_widget.addTab(self.text_hex, "🔢 十六进制预览")
        
        # 原始数据标签页
        self.text_raw = QTextEdit()
        self.text_raw.setReadOnly(True)
        self.text_raw.setFont(QFont("Consolas", 9))
        self.tab_widget.addTab(self.text_raw, "📄 原始数据")
        
        layout.addWidget(self.tab_widget, 1)
        
        # 底部按钮
        bottom_layout = QHBoxLayout()
        
        self.btn_load_json = QPushButton("📖 打开FModel JSON")
        self.btn_load_json.setToolTip("打开 FModel 导出的 JSON 文件")
        self.btn_load_json.clicked.connect(self._load_fmodel_json)
        bottom_layout.addWidget(self.btn_load_json)
        
        self.btn_fmodel_guide = QPushButton("🚀 启动FModel")
        self.btn_fmodel_guide.setToolTip("启动 FModel 工具（已内置）")
        self.btn_fmodel_guide.clicked.connect(self._open_fmodel_download)
        bottom_layout.addWidget(self.btn_fmodel_guide)
        
        bottom_layout.addStretch()
        
        self.btn_export = QPushButton("💾 导出信息")
        self.btn_export.setEnabled(False)
        self.btn_export.clicked.connect(self._export_info)
        bottom_layout.addWidget(self.btn_export)
        
        self.btn_clear = QPushButton("🗑️ 清空")
        self.btn_clear.clicked.connect(self._clear_results)
        bottom_layout.addWidget(self.btn_clear)
        
        layout.addLayout(bottom_layout)
        
    def _select_file(self):
        """选择单个文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择 UAsset 文件",
            "",
            "UAsset Files (*.uasset);;All Files (*.*)"
        )
        
        if file_path:
            self._parse_file(file_path)
    
    def _select_folder(self):
        """选择文件夹批量扫描"""
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "选择包含 UAsset 文件的文件夹"
        )
        
        if folder_path:
            # 查找所有 .uasset 文件
            uasset_files = list(Path(folder_path).rglob("*.uasset"))
            
            if not uasset_files:
                QMessageBox.warning(self, "警告", "所选文件夹中未找到 .uasset 文件")
                return
            
            # 显示找到的文件数量，让用户选择第一个
            reply = QMessageBox.question(
                self,
                "找到文件",
                f"找到 {len(uasset_files)} 个 .uasset 文件\n是否解析第一个文件？\n\n{uasset_files[0]}",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self._parse_file(str(uasset_files[0]), base_path=folder_path)
    
    def _parse_file(self, file_path, base_path=None, prefer_csharp: Optional[bool] = None, force_csharp: bool = False):
        """解析文件"""
        self.current_file = file_path
        self.label_current_file.setText(f"当前文件: {file_path}")
        
        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # 不确定进度
        
        # 禁用按钮
        self.btn_select_file.setEnabled(False)
        self.btn_select_folder.setEnabled(False)
        
        # 创建并启动解析线程
        if prefer_csharp is None:
            prefer_csharp = self.prefer_csharp
        self.parser_thread = UAssetParserThread(
            file_path,
            base_path,
            prefer_csharp=prefer_csharp,
            force_csharp=force_csharp,
        )
        self.parser_thread.finished.connect(self._on_parse_finished)
        self.parser_thread.error.connect(self._on_parse_error)
        self.parser_thread.start()
    
    def _on_parse_finished(self, result):
        """解析完成"""
        self.progress_bar.setVisible(False)
        self.btn_select_file.setEnabled(True)
        self.btn_select_folder.setEnabled(True)
        self.btn_export.setEnabled(True)
        
        # 显示基本信息
        try:
            self._display_info(result)
        except Exception as e:
            self.tree_info.clear()
            QTreeWidgetItem(self.tree_info, ['错误', f"基础信息显示失败: {e}"])
        
        # 显示名称表
        try:
            self._display_name_table(result.get('name_table', {}))
        except Exception as e:
            self.tree_names.clear()
            QTreeWidgetItem(self.tree_names, ['错误', f"名称表显示失败: {e}", ''])
        
        # 显示属性数据
        try:
            self._display_properties(result.get('properties', {}))
        except Exception as e:
            self.tree_properties.clear()
            QTreeWidgetItem(self.tree_properties, ['错误', f"属性显示失败: {e}", ''])
        
        # 显示十六进制预览
        self.text_hex.setText(result.get('raw_hex', ''))
        
        # 显示原始数据（字典格式）
        import json
        display_result = result.copy()
        display_result.pop('raw_hex', None)  # 移除十六进制数据避免重复
        self.text_raw.setText(json.dumps(display_result, indent=2, ensure_ascii=False))
        
    def _on_parse_error(self, error_msg):
        """解析错误"""
        self.progress_bar.setVisible(False)
        self.btn_select_file.setEnabled(True)
        self.btn_select_folder.setEnabled(True)
        
        QMessageBox.critical(self, "解析错误", f"解析文件时出错：\n{error_msg}")
    
    def _display_info(self, result):
        """在树形控件中显示信息"""
        self.tree_info.clear()
        
        # 文件基本信息
        file_item = QTreeWidgetItem(self.tree_info, ['文件信息', ''])
        file_item.setExpanded(True)
        
        QTreeWidgetItem(file_item, ['文件路径', result.get('file_path', '')])
        QTreeWidgetItem(file_item, ['相对路径', result.get('relative_path', '')])
        QTreeWidgetItem(file_item, ['文件大小', f"{result.get('file_size', 0):,} 字节"])
        if result.get('properties_source'):
            QTreeWidgetItem(file_item, ['Property Parser', result.get('properties_source')])
        if result.get('asset_type_hint'):
            QTreeWidgetItem(file_item, ['Asset Type (hint)', result.get('asset_type_hint')])
        
        # 头部信息
        header = result.get('header', {})
        header_item = QTreeWidgetItem(self.tree_info, ['头部信息', ''])
        header_item.setExpanded(True)
        
        # 显示所有头部字段
        for key, value in header.items():
            if key == 'is_valid_uasset':
                status = '✓ 有效' if value else '✗ 无效'
                item = QTreeWidgetItem(header_item, ['文件有效性', status])
                if value:
                    item.setForeground(1, QColor(0, 150, 0))
                else:
                    item.setForeground(1, QColor(200, 0, 0))
            elif key == 'error' or key == 'parse_error':
                item = QTreeWidgetItem(header_item, ['错误', str(value)])
                item.setForeground(1, QColor(200, 0, 0))
            elif key == 'unreal_engine_version':
                # 高亮显示引擎版本
                item = QTreeWidgetItem(header_item, ['Unreal Engine 版本', str(value)])
                item.setForeground(1, QColor(0, 200, 255))
            elif key == 'package_name' and '<解码失败' in str(value):
                item = QTreeWidgetItem(header_item, ['包名', str(value)])
                item.setForeground(1, QColor(255, 150, 0))
            else:
                # 格式化键名
                display_key = key.replace('_', ' ').title()
                QTreeWidgetItem(header_item, [display_key, str(value)])
    
    def _display_name_table(self, name_table):
        """显示名称表"""
        self.tree_names.clear()
        
        if 'error' in name_table:
            error_item = QTreeWidgetItem(self.tree_names, ['错误', name_table['error'], ''])
            error_item.setForeground(0, QColor(200, 0, 0))
            return
        
        names = name_table.get('names', [])
        for name_entry in names:
            if 'error' in name_entry:
                QTreeWidgetItem(self.tree_names, [
                    str(name_entry.get('index', '?')),
                    f"<错误: {name_entry['error']}>",
                    ''
                ])
            else:
                item = QTreeWidgetItem(self.tree_names, [
                    str(name_entry.get('index', '')),
                    name_entry.get('name', ''),
                    name_entry.get('offset', '0x00000000')  # 已经是字符串格式
                ])
                # 高亮重要的名称
                name_value = name_entry.get('name', '')
                if name_value.startswith(('Blueprint', 'Class', 'Struct', 'Enum')):
                    item.setForeground(1, QColor(0, 200, 255))
        
        # 添加统计信息
        if names:
            summary_text = f"显示 {len(names)} / {name_table.get('count', 0)} 个名称"
            
            # 如果有解析错误，显示
            if 'parse_errors' in name_table:
                summary_text += f" (有 {len(name_table['parse_errors'])} 个错误)"
            
            summary = QTreeWidgetItem(self.tree_names, [
                '总计',
                summary_text,
                ''
            ])
            summary.setForeground(1, QColor(100, 255, 100))
            
            # 显示错误详情
            if 'parse_errors' in name_table:
                for i, error in enumerate(name_table['parse_errors'][:5]):  # 只显示前5个错误
                    error_item = QTreeWidgetItem(self.tree_names, [
                        f'错误{i+1}',
                        error,
                        ''
                    ])
                    error_item.setForeground(1, QColor(255, 100, 100))
        elif not name_table.get('names'):
            # 如果没有解析到任何名称，显示提示
            hint = QTreeWidgetItem(self.tree_names, [
                '提示',
                '未能解析到名称表数据，可能是文件格式不支持',
                ''
            ])
            hint.setForeground(1, QColor(255, 200, 0))
    
    def _display_properties(self, properties_data):
        """显示对象属性数据"""
        self.tree_properties.clear()
        
        if 'error' in properties_data:
            error_item = QTreeWidgetItem(self.tree_properties, ['错误', properties_data['error'], ''])
            error_item.setForeground(0, QColor(200, 0, 0))
            return

        source = properties_data.get('source')
        if source:
            source_item = QTreeWidgetItem(self.tree_properties, [f"Source: {source}", '', ''])
            source_item.setForeground(0, QColor(0, 200, 255))
        
        warning = properties_data.get('warning')
        if warning:
            warning_item = QTreeWidgetItem(self.tree_properties, ['Warning', warning, ''])
            warning_item.setForeground(0, QColor(255, 180, 0))
        
        objects = properties_data.get('objects', [])
        
        for obj in objects:
            if 'error' in obj:
                QTreeWidgetItem(self.tree_properties, [
                    f"对象 #{obj.get('index', '?')}",
                    f"<错误: {obj['error']}>",
                    ''
                ])
                continue
            
            # 创建对象节点
            obj_name = obj.get('name', '<未知>')
            obj_size = obj.get('size', 0)
            obj_item = QTreeWidgetItem(self.tree_properties, [
                f"📦 {obj_name}",
                f"对象",
                f"大小: {obj_size:,} 字节"
            ])
            obj_item.setExpanded(True)
            obj_item.setForeground(0, QColor(100, 200, 255))
            
            # 添加属性
            properties = obj.get('properties', [])
            for prop in properties:
                self._add_property_item(obj_item, prop)
        
        # 添加统计信息
        if objects:
            summary = QTreeWidgetItem(self.tree_properties, [
                '📊 统计',
                f"解析了 {len(objects)} 个对象",
                ''
            ])
            summary.setForeground(0, QColor(100, 255, 100))
    
    def _add_property_item(self, parent_item, prop):
        """递归添加属性项"""
        prop_name = prop.get('name', '<未知>')
        prop_type = prop.get('type', '<未知>')
        prop_value = prop.get('value')
        
        # 格式化值的显示
        value_str = self._format_property_value(prop_value, prop_type)
        
        prop_item = QTreeWidgetItem(parent_item, [
            prop_name,
            prop_type,
            value_str
        ])
        
        # 根据类型设置颜色
        if prop_type == "BoolProperty":
            prop_item.setForeground(2, QColor(100, 255, 100) if prop_value else QColor(255, 100, 100))
        elif prop_type in ["IntProperty", "FloatProperty", "ByteProperty"]:
            prop_item.setForeground(2, QColor(255, 200, 100))
        elif prop_type in ["StrProperty", "NameProperty", "TextProperty"]:
            prop_item.setForeground(2, QColor(150, 255, 150))
        
        # 如果是复杂类型，添加子项
        if isinstance(prop_value, dict):
            if 'struct_type' in prop_value:
                # 结构体
                struct_data = prop_value.get('data', {})
                if isinstance(struct_data, dict):
                    for key, val in struct_data.items():
                        if key not in ['raw_hex']:
                            child_item = QTreeWidgetItem(prop_item, [
                                str(key),
                                type(val).__name__,
                                str(val)[:100]
                            ])
            elif 'items' in prop_value and isinstance(prop_value['items'], dict):
                # Map
                for key, val in list(prop_value['items'].items())[:20]:
                    child_item = QTreeWidgetItem(prop_item, [
                        f"[{key}]",
                        type(val).__name__,
                        str(val)[:100]
                    ])
            elif 'items' in prop_value and isinstance(prop_value['items'], list):
                # Array
                for i, item in enumerate(prop_value['items'][:20]):
                    child_item = QTreeWidgetItem(prop_item, [
                        f"[{i}]",
                        type(item).__name__,
                        str(item)[:100]
                    ])
    
    def _format_property_value(self, value, prop_type):
        """格式化属性值以供显示"""
        if value is None:
            return "<空>"
        
        if isinstance(value, bool):
            return "✓ True" if value else "✗ False"
        
        if isinstance(value, (int, float)):
            return str(value)
        
        if isinstance(value, str):
            if len(value) > 100:
                return value[:97] + "..."
            return value
        
        if isinstance(value, dict):
            # 结构体或复杂对象
            if 'struct_type' in value:
                return f"<{value['struct_type']}>"
            elif 'array_type' in value:
                count = value.get('count', 0)
                return f"数组[{count}] <{value['array_type']}>"
            elif 'key_type' in value:
                count = value.get('count', 0)
                return f"Map[{count}] <{value['key_type']}, {value['value_type']}>"
            elif 'enum_type' in value:
                return f"{value['enum_type']}::{value.get('value', '?')}"
            elif 'object_index' in value:
                return f"对象引用 #{value['object_index']}"
            elif 'x' in value and 'y' in value and 'z' in value:
                # Vector
                return f"({value['x']:.2f}, {value['y']:.2f}, {value['z']:.2f})"
            elif 'error' in value:
                return f"<错误: {value['error']}>"
            else:
                return str(value)[:100]
        
        return str(value)[:100]
    
    def _export_info(self):
        """导出解析信息到文件"""
        if not self.current_file:
            return
        
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存解析信息",
            f"{Path(self.current_file).stem}_info.txt",
            "Text Files (*.txt);;JSON Files (*.json);;All Files (*.*)"
        )
        
        if save_path:
            try:
                content = self.text_raw.toPlainText()
                with open(save_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                QMessageBox.information(self, "成功", f"信息已导出到：\n{save_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败：\n{str(e)}")
    
    def _clear_results(self):
        """清空结果"""
        self.tree_info.clear()
        self.tree_names.clear()
        self.tree_properties.clear()
        self.text_hex.clear()
        self.text_raw.clear()
        self.text_fmodel.clear()
        self.label_current_file.setText("未选择文件")
        self.current_file = None
        self.btn_export.setEnabled(False)
    
    def _load_fmodel_json(self):
        """加载 FModel 导出的 JSON 文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择 FModel 导出的 JSON 文件",
            "",
            "JSON Files (*.json);;All Files (*.*)"
        )
        
        if not file_path:
            return
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self._display_fmodel_json(data, file_path)
            
            # 切换到 FModel JSON 标签页
            for i in range(self.tab_widget.count()):
                if "FModel JSON" in self.tab_widget.tabText(i):
                    self.tab_widget.setCurrentIndex(i)
                    break
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"读取 JSON 文件失败:\n{e}")
    
    def _display_fmodel_json(self, data, file_path):
        """显示 FModel JSON 数据"""
        output = []
        output.append("=" * 80)
        output.append(f"文件: {Path(file_path).name}")
        output.append("=" * 80)
        output.append("")
        
        # 基本信息
        if isinstance(data, dict):
            output.append("📋 基本信息:")
            for key in ['Name', 'Type', 'Class', 'Super', 'AssetObjectVersion', 'PackageFlags']:
                if key in data:
                    output.append(f"  {key}: {data[key]}")
            output.append("")
            
            # 属性
            if 'Properties' in data and data['Properties']:
                props = data['Properties']
                output.append(f"🔧 属性 ({len(props)} 个):")
                output.append("")
                
                for prop in props:
                    if isinstance(prop, dict):
                        prop_name = prop.get('Name', 'Unknown')
                        prop_type = prop.get('Type', 'Unknown')
                        prop_value = prop.get('Value', 'N/A')
                        
                        output.append(f"  [{prop_type}] {prop_name}")
                        
                        # 格式化值的显示
                        if isinstance(prop_value, dict):
                            output.append(f"    = {{")
                            for k, v in prop_value.items():
                                output.append(f"        {k}: {v}")
                            output.append(f"    }}")
                        elif isinstance(prop_value, list):
                            output.append(f"    = [{len(prop_value)} 项]")
                            for idx, item in enumerate(prop_value[:5]):  # 只显示前5项
                                output.append(f"        [{idx}] {item}")
                            if len(prop_value) > 5:
                                output.append(f"        ... 还有 {len(prop_value) - 5} 项")
                        else:
                            output.append(f"    = {prop_value}")
                        output.append("")
            else:
                output.append("⚠ 未找到属性数据")
                output.append("")
            
            # 导出数据
            if 'Exports' in data and data['Exports']:
                exports = data['Exports']
                output.append(f"📦 导出 ({len(exports)} 个):")
                for i, export in enumerate(exports[:10]):  # 只显示前10个
                    if isinstance(export, dict):
                        name = export.get('ObjectName', export.get('Name', f'Export_{i}'))
                        exp_type = export.get('Type', export.get('ClassName', 'Unknown'))
                        output.append(f"  [{i}] {name} ({exp_type})")
                if len(exports) > 10:
                    output.append(f"  ... 还有 {len(exports) - 10} 个")
                output.append("")
            
            # 导入数据
            if 'Imports' in data and data['Imports']:
                imports = data['Imports']
                output.append(f"📥 导入 ({len(imports)} 个):")
                for i, imp in enumerate(imports[:10]):  # 只显示前10个
                    if isinstance(imp, dict):
                        name = imp.get('ObjectName', imp.get('Name', f'Import_{i}'))
                        class_name = imp.get('ClassName', imp.get('ClassPackage', 'Unknown'))
                        output.append(f"  [{i}] {name} (来自: {class_name})")
                if len(imports) > 10:
                    output.append(f"  ... 还有 {len(imports) - 10} 个")
                output.append("")
            
            # 完整 JSON（美化）
            output.append("-" * 80)
            output.append("📄 完整数据 (JSON):")
            output.append("-" * 80)
            output.append(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            output.append(json.dumps(data, indent=2, ensure_ascii=False))
        
        self.text_fmodel.setText('\n'.join(output))
        self.label_current_file.setText(f"FModel JSON: {Path(file_path).name}")
    
    def _open_fmodel_download(self):
        """启动 FModel 或打开下载页面"""
        import subprocess
        from pathlib import Path
        
        # 查找 FModel.exe
        fmodel_paths = [
            Path(__file__).parent.parent.parent / 'tools' / 'FModel' / 'FModel.exe',
            Path.home() / 'Downloads' / 'FModel' / 'FModel.exe',
            Path('C:/Program Files/FModel/FModel.exe'),
        ]
        
        fmodel_exe = None
        for path in fmodel_paths:
            if path.exists():
                fmodel_exe = path
                break
        
        if fmodel_exe:
            # 启动 FModel
            try:
                subprocess.Popen([str(fmodel_exe)], shell=True)
                QMessageBox.information(
                    self,
                    "FModel 已启动",
                    f"FModel 已启动！\n\n"
                    f"位置: {fmodel_exe}\n\n"
                    "使用步骤:\n"
                    "1. Directory → Add Undetected Game\n"
                    "2. 选择 UE 项目文件夹\n"
                    "3. 右键 .uasset → Export Raw Data (.json)\n"
                    "4. 回到此工具，点击 '📖 打开FModel JSON' 按钮"
                )
            except Exception as e:
                QMessageBox.critical(self, "启动失败", f"无法启动 FModel:\n{e}")
        else:
            # 未找到，打开下载页
            import webbrowser
            webbrowser.open('https://fmodel.app/download')
            
            QMessageBox.information(
                self,
                "需要下载 FModel",
                "未找到 FModel，已在浏览器中打开下载页\n\n"
                "下载后请放到以下任一位置:\n"
                f"1. {fmodel_paths[0]}\n"
                f"2. {fmodel_paths[1]}\n\n"
                "或者运行下载脚本:\n"
                "python download_fmodel.py"
            )
    
    def _show_csharp_guide(self):
        """显示C#库集成指南"""
        try:
            from utils.uasset_csharp_bridge import UAssetCSharpBridge
            
            bridge = UAssetCSharpBridge()
            guide = bridge.get_installation_guide()
            
            # 创建对话框
            dialog = QMessageBox(self)
            dialog.setWindowTitle("C# 库集成指南")
            dialog.setText("使用主流 C# 库获取完整的 UProperty 支持")
            dialog.setDetailedText(guide)
            dialog.setIcon(QMessageBox.Icon.Information)
            dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
            
            # 设置详细文本框大小
            text_edit = dialog.findChild(QTextEdit)
            if text_edit:
                text_edit.setMinimumSize(700, 500)
                text_edit.setFont(QFont("Consolas", 9))
            
            dialog.exec()
        except Exception as e:
            QMessageBox.warning(self, "错误", f"加载指南失败:\n{str(e)}")

    def _use_csharp_parser(self):
        """使用 C# 解析器重新解析当前文件。"""
        if not self.current_file:
            self._show_csharp_guide()
            return
        self._parse_file(self.current_file, prefer_csharp=True, force_csharp=True)


if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    tool = UAssetReaderTool()
    tool.resize(1000, 700)
    tool.show()
    sys.exit(app.exec())
