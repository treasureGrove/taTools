# Premium 3D UI - 使用指南

## 🎨 全新3D UI特性

### 核心功能
1. **3D卡片效果**
   - 鼠标悬停时卡片抬升
   - 根据鼠标位置实时3D倾斜
   - 流畅的缩放动画（1.0 → 1.05）

2. **粒子背景动画**
   - 50个动态粒子实时运动
   - 粒子间智能连线（距离<150px）
   - 33 FPS流畅动画

3. **玻璃态UI**
   - 半透明毛玻璃背景
   - 渐变边框
   - 光晕效果

4. **高级动画**
   - 点击波纹效果
   - 悬停光晕增强
   - 平滑过渡动画

## 📁 文件结构

```
ui/
  premium_main_window.py      # Premium 3D主窗口
resources/
  qss/
    premium_theme.qss          # 高级渐变主题
utils/
  style_loader.py              # 更新支持premium主题
main.py                        # 使用PremiumMainWindow
```

## 🎯 核心组件说明

### 1. ParticleBackground - 粒子背景
```python
# 粒子系统
- 50个随机粒子
- 自动边界反弹
- 粒子间自动连线
- 渐变背景
```

### 2. Tool3DCard - 3D工具卡片
```python
# 3D效果参数
scale_value: 1.0 ~ 1.05       # 缩放倍数
tilt_x/tilt_y: -15° ~ 15°     # 倾斜角度
glow_intensity: 0.0 ~ 1.0     # 光晕强度

# 动画时长
scale_anim: 300ms             # 缩放动画
glow_anim: 300ms              # 光晕动画
click_anim: 100ms             # 点击动画
```

### 3. PremiumMainWindow - 主窗口
- 无边框设计
- 可拖动顶部栏
- 自定义窗口控制按钮
- 粒子背景层
- 3D卡片网格布局

## 🎨 3D效果实现原理

### 卡片3D倾斜算法
```python
# 计算鼠标相对位置
center_x = width / 2
center_y = height / 2

# 计算倾斜角度
tilt_x = ((mouse_y - center_y) / center_y) * 15
tilt_y = ((mouse_x - center_x) / center_x) * -15

# 应用变换
transform.shear(tilt_y * 0.5 / 100, tilt_x * 0.5 / 100)
```

### 光晕效果实现
```python
# 径向渐变光晕
glow_gradient = QRadialGradient(center_x, center_y, radius)
glow_gradient.setColorAt(0, QColor(255, 140, 210, alpha))
glow_gradient.setColorAt(1, QColor(255, 140, 210, 0))
```

## 🎮 交互效果

### 悬停效果
- 卡片放大到1.05倍
- 光晕强度从0增加到1
- 阴影扩散（20px → 50px）
- 阴影透明度增强（80 → 180）

### 点击效果
- 快速缩小到0.95倍（100ms）
- 释放后弹回1.05倍（300ms）
- 触发工具打开

### 鼠标移动
- 实时计算3D倾斜角度
- 平滑的倾斜跟随

## 🎨 主题颜色

### 主色调
```css
Primary Pink:    #FF6EC7
Secondary Pink:  #FF8CD2
Purple:          #DA5FFF
Light Pink:      #FFB4E6
```

### 渐变方案
```css
/* 卡片渐变 */
background: qlineargradient(
  stop:0 rgba(255, 255, 255, 240),
  stop:1 rgba(255, 250, 255, 230)
);

/* 边框渐变 */
border: qlineargradient(
  stop:0 rgba(255, 180, 230, 150),
  stop:1 rgba(230, 160, 255, 150)
);
```

## 🚀 性能优化

### 粒子系统
- 33 FPS更新频率
- 仅更新可见区域
- 简化的碰撞检测

### 动画系统
- 使用QPropertyAnimation硬件加速
- OutCubic缓动曲线
- 避免重复动画触发

### 绘制优化
- 启用抗锯齿
- 使用缓存的渐变对象
- 避免不必要的重绘

## 🛠 自定义

### 修改粒子数量
```python
# ParticleBackground.init_particles()
for _ in range(50):  # 修改这个数字
    self.particles.append(...)
```

### 修改动画时长
```python
# Tool3DCard.setup_animations()
self.scale_anim.setDuration(300)  # 毫秒
self.glow_anim.setDuration(300)
```

### 修改3D倾斜强度
```python
# Tool3DCard.mouseMoveEvent()
self.tilt_x = ((mouse_y - center_y) / center_y) * 15  # 修改15
self.tilt_y = ((mouse_x - center_x) / center_x) * -15
```

### 添加新工具卡片
```python
# PremiumMainWindow.setup_ui()
tools = [
    ("tool_id", "工具名称", "工具描述", "图标"),
    # 添加新工具...
]
```

## 📊 动画流程图

```
鼠标进入
  ↓
启动缩放动画 (1.0 → 1.05, 300ms)
  ↓
启动光晕动画 (0.0 → 1.0, 300ms)
  ↓
鼠标移动时3D倾斜跟随
  ↓
鼠标点击
  ↓
快速缩小 (→ 0.95, 100ms)
  ↓
释放后恢复 (→ 1.05, 300ms)
  ↓
触发工具打开
  ↓
鼠标离开
  ↓
恢复原始状态 (→ 1.0, 300ms)
```

## 🎯 与Modern UI对比

| 特性 | Modern UI | Premium 3D UI |
|------|-----------|---------------|
| 动画效果 | 基础缩放 | 3D倾斜+缩放+光晕 |
| 背景 | 静态渐变 | 动态粒子系统 |
| 卡片交互 | 2D悬停 | 3D鼠标跟随 |
| 视觉层次 | 扁平化 | 立体景深 |
| 性能消耗 | 低 | 中等 |
| 视觉冲击 | ★★★☆☆ | ★★★★★ |

## 💡 使用建议

1. **性能考虑**
   - 粒子数量建议在30-80之间
   - 低配置设备可关闭粒子效果

2. **视觉效果**
   - 3D倾斜角度15°最佳
   - 光晕强度1.0最合适
   - 缩放比例1.05最自然

3. **交互体验**
   - 动画时长300ms最流畅
   - 点击动画100ms最灵敏
   - 阴影模糊50px最美观

## 🎨 扩展功能建议

1. **波纹扩散效果**
   - 点击时从中心扩散
   - 使用QTimer逐帧绘制

2. **卡片翻转动画**
   - QPropertyAnimation + 3D旋转
   - 背面显示工具详情

3. **主题切换动画**
   - 淡入淡出过渡
   - 使用QGraphicsOpacityEffect

4. **粒子连线动画**
   - 动态透明度变化
   - 脉冲效果

## 🚀 启动使用

```bash
python main.py
```

窗口将自动加载Premium 3D主题，展示3D卡片网格和粒子背景动画！
