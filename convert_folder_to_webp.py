"""批量将文件夹内图片转换为 WebP 的小工具

用法示例:
    python convert_folder_to_webp.py input_folder output_folder --quality 80 --recursive --overwrite

脚本会遍历输入文件夹（可选递归），把识别的图片保存为 WebP，保留子目录结构。
"""
from pathlib import Path
from PIL import Image
import argparse
import sys
import os
import shutil
import subprocess
from shutil import which

IMAGE_EXTS = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.tif', '.webp', '.tga'}


def find_images(folder: Path, recursive: bool = True):
    if recursive:
        for p in folder.rglob('*'):
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
                yield p
    else:
        for p in folder.iterdir():
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
                yield p


def convert_image_to_webp(src: Path, dst: Path, quality: int, overwrite: bool):
    try:
        dst_parent = dst.parent
        dst_parent.mkdir(parents=True, exist_ok=True)

        if dst.exists() and not overwrite:
            return False, 'exists'

        # 如果源文件已是 webp（或目标格式）并且不需要处理，直接复制以保证大小
        try:
            with Image.open(src) as _imgc:
                src_fmt = _imgc.format
                src_mode = _imgc.mode
        except Exception:
            src_fmt = None
            src_mode = None
        target_fmt = 'WEBP'
        if src_fmt and src_fmt.upper() == target_fmt and not ('A' in (src_mode or '')):
            shutil.copy2(src, dst)
            return True, None

            with Image.open(src) as img:
                # Convert palette or P mode to RGBA/RGB as needed
                if img.mode in ('P', 'RGBA', 'LA'):
                    img = img.convert('RGBA')
                else:
                    img = img.convert('RGB')

                # save with shrinking attempts to avoid larger outputs
                try:
                    src_size = src.stat().st_size
                except Exception:
                    src_size = None

                # Prefer system cwebp when available for consistent WebP encoding
                if which('cwebp'):
                    # invoke cwebp directly on source
                    try:
                        cmd = [which('cwebp'), '-q', str(int(quality)), str(src), '-o', str(dst)]
                        subprocess.run(cmd, check=True)
                    except Exception:
                        # fallback to Pillow
                        ok, msg = convert_image(src, dst, 'WEBP', quality=int(quality), overwrite=overwrite)
                        if not ok:
                            return False, msg
                else:
                    save_kwargs = {'format': 'WEBP', 'quality': int(quality), 'method': 6, 'optimize': True}
                    img.save(dst, **save_kwargs)
                if src_size is not None:
                    dst_size = dst.stat().st_size
                    if dst_size > src_size:
                        # try reducing quality progressively
                        q = max(30, int(quality) - 10)
                        while q >= 30:
                            img.save(dst, format='WEBP', quality=q, method=6, optimize=True)
                            if dst.stat().st_size <= src_size:
                                break
                            q -= 10

        return True, None
    except Exception as e:
        return False, str(e)


def main():
    parser = argparse.ArgumentParser(description='Convert all images in a folder to WebP.')
    parser.add_argument('input', help='Input folder containing images')
    parser.add_argument('output', help='Output folder to write WebP images')
    parser.add_argument('--quality', '-q', type=int, default=80, help='WebP quality (1-100)')
    parser.add_argument('--recursive', '-r', action='store_true', help='Recursively process subfolders')
    parser.add_argument('--overwrite', '-o', action='store_true', help='Overwrite existing files in output')
    parser.add_argument('--preserve-names', action='store_true', help='Keep original file names and extensions (adds .webp)')
    parser.add_argument('--mode', '-m', choices=['separate', 'direct', 'incremental'], default='separate',
                        help='工作模式：separate=输出到目标文件夹(默认)，direct=在原地直接替换为 .webp，incremental=仅当源更新或目标不存在时替换')

    args = parser.parse_args()

    input_folder = Path(args.input)
    output_folder = Path(args.output)

    if not input_folder.exists() or not input_folder.is_dir():
        print(f'输入文件夹不存在或不是目录: {input_folder}', file=sys.stderr)
        sys.exit(2)

    total = 0
    converted = 0
    skipped = 0
    errors = 0

    def needs_conversion(src: Path, dst: Path, mode: str, overwrite_flag: bool) -> bool:
        if mode == 'direct':
            # always convert in direct mode unless target exists and overwrite is False
            if dst.exists() and not overwrite_flag:
                return False
            return True

        # separate or incremental modes use target in output folder
        if not dst.exists():
            return True
        if overwrite_flag:
            return True
        if mode == 'incremental':
            try:
                return src.stat().st_mtime > dst.stat().st_mtime
            except Exception:
                return True
        # default: separate and exists -> skip
        return False

    for src in find_images(input_folder, recursive=args.recursive):
        total += 1
        # Build destination path preserving relative structure
        rel = src.relative_to(input_folder)
        if args.mode == 'direct':
            dst = src.with_suffix('.webp')
        else:
            if args.preserve_names:
                dst = output_folder / rel.with_suffix(rel.suffix + '.webp')
            else:
                dst = (output_folder / rel).with_suffix('.webp')

        if not needs_conversion(src, dst, args.mode, args.overwrite):
            skipped += 1
            print(f'SKIPPED (up-to-date or exists): {dst}')
            continue

        ok, reason = convert_image_to_webp(src, dst, args.quality, args.overwrite)
        # If direct mode succeeded, remove original (replace)
        if ok and args.mode == 'direct':
            try:
                if src.exists():
                    os.remove(src)
            except Exception as e:
                print(f'WARN: 无法删除原始文件 {src}: {e}')
        if ok:
            converted += 1
            print(f'CONVERTED: {src} -> {dst}')
        else:
            if reason == 'exists':
                skipped += 1
                print(f'SKIPPED (exists): {dst}')
            else:
                errors += 1
                print(f'ERROR: {src} -> {reason}')

    print('\nSummary:')
    print(f'  Total images found: {total}')
    print(f'  Converted: {converted}')
    print(f'  Skipped: {skipped}')
    print(f'  Errors: {errors}')


if __name__ == '__main__':
    main()
