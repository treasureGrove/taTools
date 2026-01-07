"""Image conversion helper library used by UI and CLI.

Features:
- Prefer system `cwebp` when available for WebP encoding.
- Copy files when no processing needed to preserve exact bytes.
- Fallback to Pillow and iterative quality reduction when needed.
"""
from pathlib import Path
from PIL import Image
import os
import shutil
import subprocess
import tempfile
from shutil import which
from typing import Union, Tuple
import math


def is_ffmpeg_available() -> bool:
    return which('ffmpeg') is not None


def is_cwebp_available() -> bool:
    return which('cwebp') is not None


def is_gif2webp_available() -> bool:
    return which('gif2webp') is not None


def _call_cwebp(src_path: str, dst_path: str, quality: int, lossless: bool = False) -> bool:
    """调用cwebp进行WebP压缩，使用最优化参数
    
    参数说明：
    -m 6: 最高质量的压缩方法（0-6，6最慢但压缩率最好）
    -mt: 启用多线程加速
    -af: 自动调整滤镜强度
    -pass 10: 进行10次编码优化以获得最佳压缩
    -q: 质量参数（0-100）
    -lossless: 无损压缩模式
    """
    cwebp_path = which('cwebp')
    if lossless:
        # 无损模式：使用-lossless和-z 9（最高无损压缩）
        cmd = [cwebp_path, '-lossless', '-z', '9', '-m', '6', '-mt', src_path, '-o', dst_path]
    else:
        # 有损模式：使用最优参数组合
        cmd = [cwebp_path, '-q', str(int(quality)), '-m', '6', '-mt', '-af', '-pass', '10', src_path, '-o', dst_path]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        return True
    except subprocess.TimeoutExpired:
        return False
    except Exception:
        return False


def convert_image(src: Union[str, Path, Image.Image], dst: Union[str, Path], output_format: str,
                  quality: int = 80, overwrite: bool = False, src_path: Union[str, Path, None] = None,
                  min_quality: int = 30) -> Tuple[bool, str]:
    """Convert or copy an image.

    src: file path or PIL Image
    dst: destination path
    output_format: target format name like 'WEBP', 'JPEG'
    src_path: optional original file path for size comparisons and for cwebp
    Returns (success, message)
    """
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)

    fmt = output_format.upper()

    # If src is a path string, record it
    if isinstance(src, (str, Path)):
        src = Path(src)
        src_path = str(src)

    # If src is a Path and same format and no overwrite required, copy
    try:
        if isinstance(src, Path):
            # try inspect original format
            with Image.open(src) as im:
                src_fmt = im.format
                src_mode = im.mode

            if src_fmt and src_fmt.upper() == fmt and not (src_mode == 'RGBA' and fmt in ['JPG', 'JPEG', 'BMP']):
                if dst.exists() and not overwrite:
                    return False, 'exists'
                shutil.copy2(str(src), str(dst))
                return True, 'copied'
    except Exception:
        # fall through to re-encode
        pass

    # At this point, need to (re)encode — src may be PIL.Image or Path
    img_obj = None
    tmp_src = None
    try:
        if isinstance(src, Image.Image):
            img_obj = src
            # 对于AI放大后的大图（>4000px），直接用Pillow保存，跳过cwebp（太慢）
            if fmt == 'WEBP' and (img_obj.width > 4000 or img_obj.height > 4000):
                print(f"  检测到大图 ({img_obj.width}x{img_obj.height})，使用Pillow快速保存WebP")
                # 跳过cwebp，直接用Pillow
            elif fmt == 'WEBP' and is_cwebp_available():
                fd, tmp = tempfile.mkstemp(suffix='.png')
                os.close(fd)
                tmp_src = tmp
                img_obj.save(tmp_src, 'PNG')
                success = _call_cwebp(tmp_src, str(dst), quality)
                if success:
                    return True, 'cwebp'
        else:
            # src is a path-like but we didn't copy earlier
            src_path = str(src)
            if fmt == 'WEBP' and is_cwebp_available():
                ok = _call_cwebp(src_path, str(dst), quality)
                if ok:
                    return True, 'cwebp'

        # Fallback: use Pillow to save
        if img_obj is None:
            try:
                img_obj = Image.open(src_path)
                # 验证图片是否可以正常加载
                img_obj.verify()
                # verify() 后需要重新打开
                img_obj = Image.open(src_path)
                img_obj.load()  # 强制加载图片数据
            except Exception as e:
                return False, f'无法打开图片文件: {str(e)}'

        # Handle animated GIF -> animated WebP via gif2webp/ffmpeg if available
        try:
            is_animated = getattr(img_obj, 'is_animated', False)
        except Exception:
            is_animated = False
        if is_animated and img_obj.format == 'GIF':
            # If target doesn't support animation, report explicitly
            if fmt != 'WEBP':
                return False, 'animation-not-supported'

            # Gather basic stats
            frame_count = getattr(img_obj, 'n_frames', 1)
            try:
                src_size = os.path.getsize(src_path) if src_path else None
            except Exception:
                src_size = None

            # Heuristics to decide whether to downsample before conversion
            need_downsample = False
            if src_size and src_size > (10 * 1024 * 1024):
                need_downsample = True
            if frame_count and frame_count > 200:
                need_downsample = True

            # Prefer gif2webp; if large or many frames and ffmpeg available, pre-process with ffmpeg
            if is_gif2webp_available() and src_path:
                # if we need downsample and ffmpeg is available, create a reduced temporary GIF first
                tmp_for_gif2webp = None
                try:
                    if need_downsample and is_ffmpeg_available():
                        fd, tmp = tempfile.mkstemp(suffix='.gif')
                        os.close(fd)
                        tmp_for_gif2webp = tmp
                        # reduce to ~15 fps and limit width to 800px (preserve aspect)
                        vf = "fps=15,scale=if(gt(iw,800),800,iw):-1"
                        cmd_ff = [which('ffmpeg'), '-y', '-i', str(src_path), '-vf', vf, tmp_for_gif2webp]
                        subprocess.run(cmd_ff, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
                        src_to_convert = tmp_for_gif2webp
                    else:
                        src_to_convert = src_path

                    # 使用最优gif2webp参数：-m 6最高质量、-mt多线程、-mixed混合有损/无损压缩
                    cmd = [which('gif2webp'), str(src_to_convert), '-q', str(int(quality)), '-m', '6', '-mt', '-mixed', '-o', str(dst)]
                    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
                    return True, 'gif2webp'
                except subprocess.TimeoutExpired:
                    return False, 'gif2webp-timeout'
                except Exception as e:
                    # fall back to Pillow animated path
                    pass
                finally:
                    if tmp_for_gif2webp:
                        try:
                            os.remove(tmp_for_gif2webp)
                        except Exception:
                            pass

            # Fallback: try Pillow animated save but with optional frame-dropping/resizing for large GIFs
            try:
                frames = []
                for frame_index in range(frame_count):
                    img_obj.seek(frame_index)
                    frame = img_obj.copy()
                    frames.append(frame)

                # Downsample frames if needed
                if need_downsample:
                    # limit to at most 100 frames by skipping
                    max_frames = 100
                    skip = max(1, math.ceil(frame_count / max_frames))
                    new_frames = []
                    for idx, f in enumerate(frames):
                        if idx % skip != 0:
                            continue
                        # resize if width > 800
                        if f.width > 800:
                            new_w = 800
                            new_h = int(f.height * (800 / f.width))
                            f = f.resize((new_w, new_h), Image.LANCZOS)
                        new_frames.append(f)
                    frames = new_frames

                duration = img_obj.info.get('duration', 100)
                loop = img_obj.info.get('loop', 0)
                # if we dropped frames, multiply duration accordingly to keep similar speed
                if need_downsample and frame_count and len(frames) > 0:
                    duration = int(duration * (frame_count / len(frames)))

                # 使用最优Pillow WebP参数：method=6最佳压缩、exact=True保持精度
                frames[0].save(str(dst), 'WEBP', save_all=True, append_images=frames[1:], 
                              duration=duration, loop=loop, quality=int(quality), method=6, exact=True)
                return True, 'pillow-animated'
            except Exception as e:
                return False, str(e)

        # 处理颜色模式转换：确保图片模式与目标格式兼容
        original_mode = img_obj.mode
        try:
            if fmt in ['JPG', 'JPEG', 'BMP']:
                # JPG/BMP 不支持透明通道，需要转换为 RGB
                if img_obj.mode in ('RGBA', 'LA', 'P', 'PA'):
                    # 创建白色背景
                    if img_obj.mode == 'P':
                        # 调色板模式先转换为RGBA
                        img_obj = img_obj.convert('RGBA')
                    if img_obj.mode in ('RGBA', 'LA', 'PA'):
                        # 有透明通道，合成到白色背景
                        background = Image.new('RGB', img_obj.size, (255, 255, 255))
                        if img_obj.mode == 'LA':
                            img_obj = img_obj.convert('RGBA')
                        background.paste(img_obj, mask=img_obj.split()[-1] if len(img_obj.split()) > 3 else None)
                        img_obj = background
                elif img_obj.mode == 'CMYK':
                    # CMYK 转 RGB
                    img_obj = img_obj.convert('RGB')
                elif img_obj.mode == 'L':
                    # 灰度图保持不变（JPG支持灰度）
                    pass
                elif img_obj.mode not in ('RGB', 'L'):
                    # 其他模式统一转RGB
                    img_obj = img_obj.convert('RGB')
            elif fmt == 'PNG':
                # PNG 支持多种模式，但统一一些特殊模式
                if img_obj.mode == 'CMYK':
                    img_obj = img_obj.convert('RGB')
                elif img_obj.mode == 'P' and 'transparency' in img_obj.info:
                    # 带透明度的调色板模式转为RGBA
                    img_obj = img_obj.convert('RGBA')
            elif fmt == 'WEBP':
                # WebP 支持 RGB 和 RGBA
                if img_obj.mode == 'P':
                    # 调色板模式根据是否有透明度决定
                    if 'transparency' in img_obj.info:
                        img_obj = img_obj.convert('RGBA')
                    else:
                        img_obj = img_obj.convert('RGB')
                elif img_obj.mode == 'CMYK':
                    img_obj = img_obj.convert('RGB')
                elif img_obj.mode == 'LA':
                    img_obj = img_obj.convert('RGBA')
                elif img_obj.mode not in ('RGB', 'RGBA', 'L'):
                    img_obj = img_obj.convert('RGB')
        except Exception as e:
            return False, f'颜色模式转换失败 ({original_mode} -> {fmt}): {str(e)}'

        save_kwargs = {}
        if fmt in ['JPG', 'JPEG']:
            save_kwargs['quality'] = max(1, min(100, int(quality)))
            save_kwargs['optimize'] = True
            # 确保是RGB或L模式
            if img_obj.mode not in ('RGB', 'L'):
                img_obj = img_obj.convert('RGB')
        elif fmt == 'PNG':
            save_kwargs['optimize'] = True
        elif fmt == 'WEBP':
            q = max(1, min(100, int(quality)))
            save_kwargs['quality'] = q
            save_kwargs['method'] = 6  # 最佳压缩方法
            save_kwargs['exact'] = True  # 保持颜色精度
            # 当质量>90时使用无损压缩，否则使用有损压缩
            if q >= 95:
                save_kwargs['lossless'] = True
            else:
                save_kwargs['optimize'] = True

        # Save once
        try:
            # PIL保存时，JPG需要使用'JPEG'格式名
            save_format = 'JPEG' if fmt in ['JPG', 'JPEG'] else fmt
            save_format = None if fmt == 'TGA' else save_format
            img_obj.save(str(dst), save_format, **save_kwargs)
        except Exception as e:
            return False, f'保存失败: {str(e)} (模式: {img_obj.mode}, 格式: {fmt})'

        # If dst larger than source, try lowering quality progressively
        if src_path:
            try:
                src_size = os.path.getsize(src_path)
                dst_size = os.path.getsize(str(dst))
                q = int(quality)
                while dst_size > src_size and q > min_quality and fmt in ['WEBP', 'JPG', 'JPEG']:
                    q = max(min_quality, q - 10)
                    if fmt == 'WEBP' and is_cwebp_available():
                        _call_cwebp(src_path, str(dst), q)
                    else:
                        save_kwargs_local = dict(save_kwargs)
                        if fmt in ['JPG', 'JPEG']:
                            save_kwargs_local['quality'] = q
                        elif fmt == 'WEBP':
                            save_kwargs_local['quality'] = q
                        img_obj.save(str(dst), fmt if fmt != 'TGA' else None, **save_kwargs_local)
                    dst_size = os.path.getsize(str(dst))
            except Exception:
                pass

        return True, 'converted'
    except Exception as e:
        return False, str(e)
    finally:
        if tmp_src:
            try:
                os.remove(tmp_src)
            except Exception:
                pass


def batch_convert_folder(input_folder: Union[str, Path], output_folder: Union[str, Path], output_format: str,
                         quality: int = 80, recursive: bool = True, overwrite: bool = False,
                         preserve_names: bool = False) -> list:
    results = []
    input_folder = Path(input_folder)
    output_folder = Path(output_folder)
    if recursive:
        iterator = input_folder.rglob('*')
    else:
        iterator = input_folder.iterdir()

    for p in iterator:
        if p.is_file() and p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.tif', '.webp', '.tga'):
            rel = p.relative_to(input_folder)
            if preserve_names:
                dst = (output_folder / rel).with_suffix(rel.suffix + f'.{output_format.lower()}')
            else:
                dst = (output_folder / rel).with_suffix(f'.{output_format.lower()}')
            ok, msg = convert_image(p, dst, output_format, quality=quality, overwrite=overwrite, src_path=str(p))
            results.append({'src': str(p), 'dst': str(dst), 'ok': ok, 'msg': msg})

    return results
