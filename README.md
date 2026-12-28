# 武昌站漫游模拟器

**[开启你的武昌站之旅 →](https://chrischan0737-sketch.github.io/wuchang-rail/)**

一个以武汉武昌站为原型的 3D 互动漫游项目。在浏览器里走进站房、穿过候车大厅、探索站台，甚至登上一趟列车，感受从进站到出发的完整旅程。

支持电脑和手机，打开网页即可体验。

## 探索武昌站

- **自由漫游**：从西广场出发，按照自己的节奏探索站内场景。
- **交互导览**：通过地点搜索、分类导览和地图快速找到想去的区域。
- **车次展示**：查看候车屏、检票状态及沿途时刻，选择感兴趣的列车。
- **模拟乘车**：进入车厢，在座位间自由走动，体验列车出发、运行与到站。
- **沉浸式场景**：细致的建筑构件、地面材质与灯光效果，支持增强光影、自由视角和界面隐藏。

## 操作指南

| 功能 | 电脑操作 |
| --- | --- |
| 移动 / 快走 | WASD 或方向键 / 按住 Shift |
| 环顾 / 缩放 / 回正 | 拖动画面 / 滚轮 / 双击画面或按 0 |
| 跳跃 / 控制行程 | 空格：步行时跳跃，乘车时出发、暂停或继续 |
| 导览 / 地图 / 车次 | G / M / T；搜索后按回车选中首条结果 |
| 模式切换 | 1 漫游 / 2 乘车 |
| 返回起点 | Home |
| 自由视角 | V 开关；Q 降低，R 升高 |
| 界面 / 声音 | H / N |
| 操作设置 / 关闭面板 | ? / Esc |

**手机端**：摇杆控制移动，拖动屏幕环顾，双指捏合缩放，双击回正。摇杆推到底可快走，右侧按钮控制跳跃；设置中可以切换摇杆方向、调整灵敏度和视野。

**乘车体验**：在「车次」中选择列车，点击「乘车」进入车厢，再点击「出发」开启行程。漫游与乘车可以自由切换，系统会保留你的步行位置。打开其他浏览器标签页时行程会暂停，回到页面后可继续。

## 技术实现

| 技术 | 在项目中的作用 |
| --- | --- |
| **JavaScript · Three.js** | 在浏览器里绘制实时 3D 画面，实现移动、视角控制、地图导览与场景交互。 |
| **Blender · Cycles** | 制作局部建筑与场景构件，并将主候车区的光照提前烘焙，让画面保持质感与流畅度。 |
| **HTML · CSS** | 构建导览、地图、车次、设置等交互界面，并适配桌面和移动端。 |
| **Python · GitHub Actions** | 定时获取车次数据，生成供网页读取的快照。 |
| **OpenStreetMap · GitHub Pages** | 提供地图数据支撑与静态网页发布。 |

项目把程序化场景与 Blender 模型结合起来，用 Three.js 串联渲染与交互。通过设置中的「增强光影」，可以在支持的设备上体验地面反射、接触阴影等细节。

## 车次与场景数据

车次来自第三方 [12036 武昌站候车屏](https://www.12036.com/stationname-wuchang)。GitHub Actions 计划每 10 分钟采集一次，页面每分钟检查更新，并显示数据抓取时间；超过 30 分钟或跨日时会标记为过期。联网版会尽量保留最近一次有效快照，生成的本地离线版则使用内置快照。

场景参考公开资料与[武汉市城管委的航拍及实景](https://cgw.wuhan.gov.cn/CGYW_13530/SZCG_13564/202606/t20260603_2772546.shtml)制作，建筑布局与行程均为模拟体验；实际出行请以铁路官方信息为准。

## 仓库结构

这是项目的 GitHub Pages 发布仓库，收录在线体验所需的网页、场景资源与数据更新流程。

- [index.html](index.html)：网页入口
- [station/](station/)：场景资源
- [geo.json](geo.json)：地图数据
- [.github/workflows/board.yml](.github/workflows/board.yml)：候车屏数据更新流程

## 素材与署名

- 地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 ODbL 1.0。
- Three.js 许可见 [THREE-LICENSE.txt](THREE-LICENSE.txt)。
- 石材与环境光来自 Poly Haven：[Granite Tile 03](https://polyhaven.com/a/granite_tile_03)、[Granite Tile 04](https://polyhaven.com/a/granite_tile_04)、[Marble 01](https://polyhaven.com/a/marble_01)、[Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)，均按 [CC0](https://polyhaven.com/license) 使用。
