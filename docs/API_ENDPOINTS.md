# 接口清单（来自脱壳 dump 的 URL 字符串）

所有接口都是 MTOP H5：`POST https://<host>/h5/<api>/<version>/?jsv=2.7.2&appKey=<ak>&t=<ms>&sign=<md5>&api=<api>&v=<version>&...`，
body 为 `data=<json>`。`sign = md5(token + "&" + t + "&" + appKey + "&" + data)`，`token = _m_h5_tk.split("_")[0]`。

## h5api.m.goofish.com

| api | version | appKey | 用途 | 原软件功能 |
|---|---|---|---|---|
| mtop.taobao.idle.pc.detail | 1.0 | 34839810 | 商品详情 | 采集 / 查看商品 |
| mtop.taobao.idlehome.home.webpc.feed | 1.0 | 12574478 | 首页 feed | 随机采集「猜你喜欢」 |
| mtop.taobao.idlemtopsearch.pc.search | 1.0 | 34839810 | 搜索 | 搜索采集 |
| mtop.taobao.idle.web.favor.item.list | 1.0 | 34839810 | 我的收藏 | 收藏采集 |
| mtop.taobao.idle.wx.user.publish.items | 9.3/2.0 | 34839810 | 用户发布商品 | 店铺采集 |
| mtop.taobao.idle.item.downshelf | 2.0 | 34839810 | 下架 | 商品管理-下架 |
| com.taobao.idle.item.delete | 1.1 | 34839810 | 删除 | 商品管理-删除 |
| mtop.taobao.idle.fast.markdown | 1.0 | 34839810 | 快速降价 | 价格涨降 |
| mtop.taobao.idle.trade.sold.get | 4.0 | 34839810 | 已卖出订单 | 读取订单 |
| mtop.taobao.idle.rate.create | 4.0 | 34839810 | 创建评价 | 自动评论 |
| mtop.taobao.idlemessage.red.flower | 1.0 | 34839810 | 小红花 | 评论附带小红花 |
| mtop.idle.groupon.item.activity.search | 1.0 | 34839810 | 小刀活动列表 | 加载小刀列表 |
| mtop.idle.groupon.item.activity.open | 1.0 | 34839810 | 开启小刀 | 一键开启小刀 |
| mtop.idle.groupon.item.activity.close | 1.0 | 34839810 | 关闭小刀 | 一键关闭小刀 |
| mtop.idle.idleitem.publish | 1.0 | 34839810 | 发布商品 | 开始搬运/发布 |
| mtop.idle.idleitem.draft.publish | 1.0 | 34839810 | 存入草稿 | 存入草稿 |
| mtop.taobao.idle.web.user.page.head | 1.0 | 34839810 | 用户页信息 | 采集 |
| mtop.taobao.idle.web.user.page.nav | 1.0 | 34839810 | 用户页导航 | 采集 |

## acs.m.goofish.com（路径带两段版本号，如 `.../<api>/9.3/2.0/`，jsv=2.4.12，appKey=12574478）

| api | version | 用途 |
|---|---|---|
| mtop.taobao.idle.wx.user.publish.items | 9.3/2.0 | 用户发布商品（店铺采集） |
| mtop.idle.wx.xyh.item.list | 1.0/2.0 | 微信侧商品列表 |
| mtop.taobao.idle.weixin.detail | 1.0/2.0 | 微信侧商品详情 |
| mtop.taobao.idle.rule.config | 2.0/2.0 | 规则配置 |

## 其他

| 地址 | 用途 |
|---|---|
| `https://passport.goofish.com/newlogin/hasLogin.do?appName=xianyu&fromSite=77` | 登录态检查（对应原软件「登录状态失效 请重新登录」） |
| `http://acs.m.taobao.com/gw/mtop.common.getTimestamp/` | 服务器时间戳（签名用的 t 来源） |
| `http://8.134.141.126/XianYuApis` | 原软件作者的卡密校验服务器（POST JSON：Kami/machine/time/dai/isdkbb） |

## 原软件字符串里的关键提示

- `最低设置5000（5秒）发布频率` → 发布间隔 ≥ 5 秒
- `请先登录闲鱼` / `登录状态失效 请重新登录` / `令牌为空 请重新登录`
- `遇到滑块验证 请重新登录 随意搜索商品 (滑动验证) 后提取重新捕获数据`
- `该商品触发过滤词 跳过` / `价格不匹配 跳过` / `已发布记录的订单号已全部清除`
- `SUCCESS::发布商品成功` / `SUCCESS::商品存入草稿成功` / `SUCCESS::发布数量已达设置上限 停止运行`

## 响应判断

MTOP 返回 `{"ret":["SUCCESS::调用成功"],"data":{...}}`；失败时 `ret[0]` 以 `FAIL_` 开头
（常见 `FAIL_SYS_TOKEN_EXOIRED::令牌过期`、`FAIL_SYS_SESSION_EXPIRED::Session过期`、`FAIL_SYS_ILLEGAL_ACCESS::非法请求`）。
`mtop.call()` 遇到 token 类错误会自动刷新 `_m_h5_tk` 重签重试。
