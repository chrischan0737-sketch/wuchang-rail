# 武昌站漫游模拟器

https://chrischan0737-sketch.github.io/wuchang-rail/

建议使用电脑浏览器。WASD 移动，拖动环顾。车次定时更新，站房、列车运行与线路为模拟，不用于出行导航。

地图数据 geo.json © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，依据 ODbL 1.0 提供。Three.js 许可见 THREE-LICENSE.txt。

按 M 打开站图，Esc 收起。触屏使用左侧摇杆移动。在漫游、站台、乘车间切换时保留漫游位置和朝向。乘车时列车自动运行，空格暂停或继续。

车次来自 [12036 武昌站候车屏](https://www.12036.com/stationname-wuchang)，采集时间见站图面板。GitHub Actions 计划每 10 分钟采集，页面每分钟检查，调度和源站均可能延迟。抓取超过 30 分钟或跨日标为过期。断网时保留缓存。

步行时按空格跳跃，触屏点右侧「跳跃」。落地后可再次起跳。

## 模型、材质与光照

西广场、候车区域和列车使用 Blender 建模的局部构件及程序化建筑。主候车区使用 Cycles 烘焙的地面照明。点击「操作」可以切换「增强光影」，启用主候车厅地面反射、接触阴影、高光光晕和曝光调节。宽度不超过 740 像素时默认关闭。模型为模拟场景，设备细节与建筑布局并非现场测绘结果。

石材及环境光来自 Poly Haven 的 [Granite Tile 03](https://polyhaven.com/a/granite_tile_03)、[Granite Tile 04](https://polyhaven.com/a/granite_tile_04)、[Marble 01](https://polyhaven.com/a/marble_01)、[Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)，按 [CC0](https://polyhaven.com/license) 使用。
