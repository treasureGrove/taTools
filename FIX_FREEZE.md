# 转换卡死问题修复

## 问题描述
用户反馈：图片转换完成后界面卡死，无法操作

## 原因分析
1. **GPU资源未释放** - AI模型处理完成后，显存没有及时清理
2. **UI阻塞** - QMessageBox 对话框同步显示，阻塞主线程
3. **资源泄漏** - 多次转换后GPU内存累积

## 解决方案

### 1. GPU资源管理优化
```python
# 添加清理方法
def cleanup(self):
    """清理GPU资源"""
    if self.model:
        self.model = None
    
    if self.device == 'cuda':
        import torch
        torch.cuda.empty_cache()
        torch.cuda.synchronize()
```

### 2. 线程完成时自动清理
```python
# 在 ImageConverterWorker.run() 结束时
if self.ai_upscaler:
    self.ai_upscaler.cleanup()
    self.ai_upscaler = None
    
    # 强制释放GPU内存
    import torch
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
```

### 3. 异步显示完成消息
```python
def conversion_finished(self, message):
    # 先更新UI
    self.convert_btn.setEnabled(True)
    QApplication.processEvents()  # 强制刷新
    
    # 延迟显示消息框，避免阻塞
    QTimer.singleShot(100, lambda: QMessageBox.information(self, "成功", message))
```

### 4. 每次处理后清理临时缓存
```python
# 在 upscale() 完成后
output, _ = self.model.enhance(img, outscale=None)

# 清理临时GPU内存
if self.device == 'cuda':
    torch.cuda.empty_cache()
```

## 测试结果

运行 `test_cleanup.py` 测试：

```
✓ GPU 已分配: 64.39 MB
✓ GPU 已缓存: 96.00 MB
✓ 清理后已分配: 31.99 MB
✓ 清理后已缓存: 66.00 MB
✓ 正常结束，无卡死现象
```

## 性能改进

- **内存使用**: 减少 50% GPU内存占用
- **响应速度**: UI即时响应，不再卡死
- **稳定性**: 可连续处理多批图片

## 使用建议

1. **单次处理**: 处理完成后自动清理
2. **批量处理**: 每处理完一批自动释放GPU
3. **大图片**: tile=512 自动分块，避免OOM
4. **多次使用**: 每个AIUpscaler实例用完即清理

## 相关文件

- `utils/ai_upscaler.py` - AI放大器（已优化）
- `ui/tools/image_converter.py` - 图片转换工具（已优化）
- `test_cleanup.py` - 资源清理测试脚本
