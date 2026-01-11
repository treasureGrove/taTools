# AI放大进度消息显示功能

## 功能概述

为图片转换工具添加了实时进度消息显示，让用户清楚了解当前处理状态。

## UI改进

### 新增组件
1. **进度条（已有）**：显示完成百分比
2. **进度状态标签（新增）**：显示当前正在处理的文件和操作类型

### 显示位置
```
[进度条] ████████████████░░░░ 75%
[状态栏] [3/4] AI放大中: example.jpg
```

## 进度消息类型

### 1. 复制文件
```
[1/10] 复制: image001.jpg
```
- 当源格式与目标格式相同且无需处理时
- 直接复制文件，速度最快

### 2. 普通放大
```
[2/10] 放大中: image002.png
```
- 使用传统算法（Lanczos/Bicubic/Bilinear）
- 快速但质量一般

### 3. AI放大
```
[3/10] AI放大中: image003.jpg
```
- 使用Real-ESRGAN等AI模型
- 处理时间较长但质量最佳
- 会显示GPU计算状态

### 4. 格式转换
```
[4/10] 转换中: image004.bmp
```
- AI放大完成后的格式转换阶段
- 或无需放大时的直接转换

### 5. 处理完成
```
[5/10] 完成: image005.jpg
```
- 单个文件处理成功
- 进度条更新到下一阶段

### 6. 处理失败
```
[6/10] 失败: corrupt.jpg
```
- 文件处理出错但继续处理其他文件
- 同时会在错误对话框中显示详细信息

### 7. 全部完成
```
✓ 转换完成！
```
- 所有文件处理完毕
- 进度条达到100%

### 8. 处理出错
```
✗ 转换出错
```
- 严重错误导致中断
- 进度条重置为0

## 实现细节

### Signal定义
```python
class ImageConverterWorker(QThread):
    progress = Signal(int, str)  # (进度值, 消息文本)
    finished = Signal(str)
    error = Signal(str)
```

### 进度更新示例
```python
# AI放大提示
self.progress.emit(50, "[5/10] AI放大中: example.jpg")

# 转换提示
self.progress.emit(55, "[5/10] 转换中: example.jpg")

# 完成提示
self.progress.emit(60, "[5/10] 完成: example.jpg")
```

### UI组件
```python
# 进度条
self.progress_bar = QProgressBar()
self.progress_bar.setValue(0)
self.progress_bar.setTextVisible(True)

# 状态标签
self.progress_status = QLabel("准备就绪")
self.progress_status.setAlignment(Qt.AlignCenter)

# 连接信号
self.worker.progress.connect(self.update_progress)

def update_progress(self, value, message):
    self.progress_bar.setValue(value)
    self.progress_status.setText(message)
```

## 用户体验改进

### Before（之前）
- ❌ 只有进度条百分比
- ❌ 不知道正在处理哪个文件
- ❌ 不知道是在放大还是转换
- ❌ AI放大时长时间无响应感

### After（现在）
- ✅ 实时显示当前文件名
- ✅ 明确显示操作类型（复制/放大/AI放大/转换）
- ✅ 显示处理进度（当前/总数）
- ✅ AI放大时有"AI放大中"提示
- ✅ 完成状态一目了然

## 消息格式说明

### 格式规范
```
[当前序号/总数] 操作类型: 文件名
```

### 示例场景

**场景1：批量AI放大10张图片**
```
[1/10] AI放大中: photo_001.jpg
[1/10] 转换中: photo_001.jpg
[1/10] 完成: photo_001.jpg
[2/10] AI放大中: photo_002.jpg
[2/10] 转换中: photo_002.jpg
[2/10] 完成: photo_002.jpg
...
✓ 转换完成！
```

**场景2：混合处理**
```
[1/5] 复制: same_format.png
[2/5] 放大中: need_resize.jpg
[3/5] AI放大中: need_ai.bmp
[3/5] 转换中: need_ai.bmp
[4/5] 失败: corrupted.jpg
[5/5] 完成: last_one.gif
✓ 转换完成！
```

**场景3：仅格式转换**
```
[1/3] 转换中: image1.bmp
[1/3] 完成: image1.bmp
[2/3] 转换中: image2.tiff
[2/3] 完成: image2.tiff
[3/3] 转换中: image3.png
[3/3] 完成: image3.png
✓ 转换完成！
```

## 性能考虑

### 消息发送频率
- 每个文件3-4次更新（开始/处理/完成）
- 不会造成UI卡顿
- Signal/Slot机制自动线程安全

### GPU占用提示
- AI放大时明确标注"AI放大中"
- 用户知道GPU正在工作
- 避免误以为程序卡死

## 测试要点

### 测试1：单文件AI放大
1. 添加1张图片
2. 启用AI放大 + 选择任意分辨率
3. 观察状态变化：
   - "AI放大中" → "转换中" → "完成"

### 测试2：批量处理
1. 添加10张不同格式图片
2. 启用AI放大
3. 观察每个文件的进度显示
4. 确认序号正确（1/10, 2/10, ...）

### 测试3：失败处理
1. 添加一个损坏的文件
2. 观察"失败"状态显示
3. 确认继续处理后续文件

### 测试4：无需处理
1. 添加PNG文件，输出也选PNG
2. 不启用放大
3. 观察"复制"状态（最快）

### 测试5：传统放大
1. 启用放大但选择"无（传统算法）"
2. 观察"放大中"状态（非AI）

## 代码改动总结

### 修改文件
- `ui/tools/image_converter.py`

### 改动内容
1. ✅ Signal改为 `progress = Signal(int, str)`
2. ✅ 添加 `progress_status` QLabel组件
3. ✅ 新增 `update_progress(value, message)` 方法
4. ✅ Worker线程中所有 `self.progress.emit()` 加上消息参数
5. ✅ 在AI放大、转换、完成等关键点发送消息
6. ✅ 完成/错误状态更新状态标签

### 代码行数
- 新增：~20行
- 修改：~10处

## 未来改进

### 可能的扩展
1. 显示文件大小变化（前→后）
2. 显示估计剩余时间
3. 显示处理速度（张/秒）
4. 颜色区分不同状态（绿色=完成，红色=失败）
5. 历史记录面板
6. 导出处理日志
