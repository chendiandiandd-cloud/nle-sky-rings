# 电塔上空的同心圆的素材与参数

选一张上半部大面积蓝天、中央有路牌或电塔的竖图。避免皮肤或建筑占据天空。

## 如何填写

- inputs 按槽位顺序列出工作区内的真实文件路径，支持 JPEG、PNG、WebP 和 TIFF。脚本先校正 EXIF 方向，再裁切画面。
- cycle 默认关闭。只有用户接受重复素材时才可开启，按输入顺序循环填满空位。
- audio 可选，使用用户有权使用的本地音轨或带音轨的 MP4。音轨从头开始，过长截断，过短补静音，未传时导出无声视频。
- 支持从第一项开始按顺序部分覆盖 words，省略的尾项沿用默认。换字前检查字库和长度，保留必要的换行。
- 结尾模拟界面按 20 行顺序覆盖，保留空行，每行尽量简短。

以下 JSON 展示完整槽位顺序，文件名仅用于说明。执行时换成实际投放返回的相对路径。

```json
{
  "inputs": [
    "media/01.jpg"
  ],
  "words": [
    "A problem has been detected and Windows has been",
    "shut down to prevent damage to your computer.",
    "",
    "FATAL_SYSTEM_ERROR",
    "",
    "If this is the first time you've seen this Stop",
    "error screen, restart your computer. If this",
    "screen appears again, follow these steps:",
    "",
    "Check to make sure any new hardware or software",
    "is properly installed.",
    "If this is a new installation, ask your hardware",
    "or software manufacturer for any Windows updates",
    "you might need.",
    "",
    "Technical information:",
    "*** STOP: 0x0000001E (0x00000007, 0x00000004,",
    "0x00000000, 0x00000000)",
    "*** PFN_LIST_CORRUPT",
    ""
  ]
}
```

## 预览与发布前检查

靠颜色阈值区分天空。低饱和天空会启用渐隐。窗口和蓝屏只存在于画面里。

输出画布为 720 × 1280，共 250 帧，每秒 30 帧。质检图的六格从左到右、从上到下对应原时间轴第 5, 55, 113, 150, 193, 235 帧，首帧编号为 0。必要时再查看完整视频。
