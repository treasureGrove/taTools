import os
import struct
import re


def _safe_read(path, size=1024):
    with open(path, 'rb') as f:
        return f.read(size)


def get_uasset_info(path):
    """Return a dict of basic info for a .uasset file.

    The function attempts to use an external parser if available. If not,
    it falls back to a conservative binary inspection that reports file size,
    leading bytes, ASCII preview and heuristics for engine/version strings.
    """
    info = {
        'file_path': path,
        'file_size': None,
        'magic': None,
        'ascii_preview': None,
        'leading_uint32': [],
        'found_engine': None,
        'notes': [],
    }

    if not os.path.exists(path):
        info['notes'].append('file-not-found')
        return info

    try:
        info['file_size'] = os.path.getsize(path)
    except Exception:
        info['notes'].append('stat-failed')

    # Try to use ue4parse (optional dependency) if installed
    try:
        # Import is optional; if available, use it to extract proper fields
        from ue4parse import Asset

        try:
            asset = Asset(path)
            # Many ue4parse API variants exist; try to extract common fields
            meta = {}
            for key in ('engine_version', 'package_flags', 'asset_name', 'package_version'):
                if hasattr(asset, key):
                    meta[key] = getattr(asset, key)
            info.update({'meta': meta})
            return info
        except Exception:
            info['notes'].append('ue4parse-failed')
    except Exception:
        info['notes'].append('ue4parse-not-installed')

    # Fallback: binary heuristics
    try:
        data = _safe_read(path, 4096)
    except Exception:
        info['notes'].append('read-failed')
        return info

    info['magic'] = data[:4].hex()
    preview = ''.join([chr(b) if 32 <= b < 127 else '.' for b in data[:256]])
    info['ascii_preview'] = preview

    # Try to find an Engine version-like token (UE4 / UE5 or EngineVersion)
    try:
        txt = data.decode('latin1', errors='ignore')
        m = re.search(r'(UE[45][^\x00\s]{0,16})', txt)
        if m:
            info['found_engine'] = m.group(1)
        else:
            m2 = re.search(r'EngineVersion\s*[:=]\s*([0-9a-zA-Z._-]+)', txt)
            if m2:
                info['found_engine'] = m2.group(1)
    except Exception:
        pass

    # Read several leading little-endian uint32 values (heuristic)
    leading = []
    for offset in (0, 4, 8, 12, 16, 20, 24, 28):
        if len(data) >= offset + 4:
            try:
                leading.append(struct.unpack('<I', data[offset:offset+4])[0])
            except Exception:
                leading.append(None)
    info['leading_uint32'] = leading

    return info


def pretty_print(info, out=None):
    import json
    s = json.dumps(info, indent=2, ensure_ascii=False)
    if out:
        out.write(s + "\n")
    else:
        print(s)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Show basic info for .uasset files')
    parser.add_argument('paths', nargs='+', help='File(s) or directory(ies) to inspect')
    args = parser.parse_args()

    files = []
    for p in args.paths:
        if os.path.isdir(p):
            for root, _, filenames in os.walk(p):
                for name in filenames:
                    if name.lower().endswith('.uasset'):
                        files.append(os.path.join(root, name))
        else:
            files.append(p)

    for f in files:
        info = get_uasset_info(f)
        pretty_print(info)
