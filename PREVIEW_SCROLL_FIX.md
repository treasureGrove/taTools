# 图片查看器预览和滚动修复

## 修复的问题

### 1. 预览图片比例错误
**问题描述**：点击缩略图查看大图时，图片比例不正确（例如4:6变成1:9）

**原因**：
- 使用 `self.preview_label.size()` 获取尺寸时，布局可能还未完成
- 返回了最小尺寸（400x400）而不是实际可用空间
- 导致纵横比计算错误

**解决方案**：
1. 改用实际可用空间计算：
   ```python
   label_width = max(400, self.preview_label.width())
   label_height = max(400, self.preview_label.height())
   
   # 如果布局未完成，使用父容器尺寸
   if label_width < 100 or label_height < 100:
       parent_size = self.preview_label.parentWidget().size()
       label_width = max(400, parent_size.width() - 40)
       label_height = max(400, parent_size.height() - 200)
   ```

2. 创建辅助方法统一处理：
   - `get_preview_size()` - 获取预览区域实际尺寸
   - `scale_preview_pixmap()` - 统一缩放逻辑
   - `rescale_preview()` - 窗口大小改变时重新缩放

3. 监听resize事件自动调整：
   ```python
   self.preview_label.installEventFilter(self)
   ```

### 2. 直接点击滚动条无法加载图片
**问题描述**：拖动滚动条可以正常预览，但直接点击滚动条跳转时无法加载对应位置的图片

**原因**：
- 只监听了 `valueChanged` 信号
- 有50ms的延迟定时器
- 快速跳转时定时器被反复重置，导致加载延迟

**解决方案**：
1. 添加 `sliderReleased` 信号监听：
   ```python
   scroll.verticalScrollBar().sliderReleased.connect(self.on_slider_released)
   ```

2. 释放时立即加载：
   ```python
   def on_slider_released(self):
       """滚动条释放时立即加载"""
       if hasattr(self, 'scroll_timer'):
           self.scroll_timer.stop()  # 取消延迟
       self.load_visible_thumbnails()  # 立即加载
   ```

## 修改的文件

- `ui/tools/image_viewer.py`

## 修改内容

### 新增方法
1. `get_preview_size()` - 获取预览区域实际可用尺寸
2. `scale_preview_pixmap(pixmap)` - 统一的预览图片缩放方法
3. `rescale_preview()` - 响应窗口大小改变重新缩放
4. `on_slider_released()` - 滚动条释放事件处理

### 修改方法
1. `show_preview()` - 使用新的缩放方法
2. `set_channel_filter()` - 使用新的缩放方法
3. `eventFilter()` - 添加预览标签resize事件监听
4. `_create_preview_area()` - 添加事件过滤器和size policy

## 测试步骤

### 测试预览比例
1. 加载任意图片文件夹
2. 点击不同比例的图片（竖图、横图、正方形）
3. 验证预览图片比例正确
4. 调整窗口大小，验证图片自动适应

### 测试滚动加载
1. 加载大量图片（建议5000+张触发虚拟模式）
2. 直接点击滚动条的不同位置
3. 验证对应位置的图片能立即加载
4. 快速拖动滚动条验证平滑加载

## 预期效果

✅ **预览比例正确**
- 4:3的图片显示为4:3
- 16:9的图片显示为16:9
- 竖图和横图比例都正确

✅ **滚动响应及时**
- 拖动滚动条时平滑加载（50ms延迟）
- 点击滚动条时立即加载（无延迟）
- 快速跳转时正确显示目标位置的图片

✅ **窗口自适应**
- 调整窗口大小时图片自动重新缩放
- 拖动分割器时预览图自动适应
- 始终保持正确比例

## 技术细节

### 尺寸获取策略
```python
# 优先使用widget实际尺寸
label_width = max(400, self.preview_label.width())

# 如果太小（布局未完成），使用父容器
if label_width < 100:
    parent_size = self.preview_label.parentWidget().size()
    label_width = max(400, parent_size.width() - 40)
```

### 事件处理优化
- 拖动滚动条：50ms延迟，避免频繁刷新
- 点击滚动条：立即加载，提升响应速度
- resize事件：50ms延迟，避免频繁重绘

### 代码复用
统一的缩放逻辑被以下场景使用：
1. 初次加载预览图
2. 切换通道滤波
3. 窗口大小改变

---
**修复日期**：2026-01-08  
**状态**：✅ 已修复
