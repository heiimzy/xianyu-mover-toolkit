# xianyu-mover-toolkit

> 「闲鱼搬运助手 v2.1.9」逆向复现：把脱壳 + 反编译得到的接口整理成一个可用的 Python 工具包。
> 给 Agent / 脚本复用：MTOP H5 签名客户端 + 闲鱼常用接口封装 + 命令行。

## 这是什么

- **是**：原软件里用到的闲鱼 MTOP H5 接口的 Python 复现 —— Cookie 处理、MTOP 签名（`md5(token&t&appKey&data)`）、token 过期重试、各接口封装、CLI。
- **不是**：原软件的 `.e` 源码（拿不到），也不含原版 UI 与卡密校验服务器。

## 安装

```bash
git clone https://github.com/heiimzy/xianyu-mover-toolkit.git
cd xianyu-mover-toolkit
pip install -r requirements.txt
```

## 准备 Cookie

1. 浏览器登录 `goofish.com`（闲鱼），导出 Cookie 字符串（至少含 `_m_h5_tk`、`_m_h5_tk_enc`、`unb`、`cookie2`、`cna`、`_tb_token_`、`sgcookie`）。
2. 任一方式提供：
   - `export XY_COOKIE="k=v; k=v"`（Linux/macOS）或 `$env:XY_COOKIE="..."`（PowerShell）
   - 放到当前目录 `cookies.txt`
   - `--cookie "..."` / `--cookie-file path`

## 快速开始

```bash
python -m xianyu_mover.cli login-check
python -m xianyu_mover.cli detail 934097917981
python -m xianyu_mover.cli search 手机 --json
python -m xianyu_mover.cli orders --json
python -m xianyu_mover.cli downshelf 934097917981
```

## 能力清单（原软件功能 → 本工具对应命令）

| 原软件功能 | 命令 | MTOP 接口 |
|---|---|---|
| 登录态检查 | `login-check` | `passport.goofish.com/newlogin/hasLogin.do` |
| 商品详情 | `detail <item_id>` | `mtop.taobao.idle.pc.detail` |
| 随机采集「猜你喜欢」 | `feed` | `mtop.taobao.idlehome.home.webpc.feed` |
| 搜索采集 | `search <kw>` | `mtop.taobao.idlemtopsearch.pc.search` |
| 我的收藏 | `favor` | `mtop.taobao.idle.web.favor.item.list` |
| 店铺/用户商品 | `user-items <user_id>` | `mtop.taobao.idle.wx.user.publish.items` |
| 微信侧商品列表 | `wx-items <user_id>` | `mtop.idle.wx.xyh.item.list` |
| 下架商品 | `downshelf <item_id>` | `mtop.taobao.idle.item.downshelf` |
| 删除商品 | `delete <item_id>` | `com.taobao.idle.item.delete` |
| 快速降价 | `markdown <item_id> <price_cent>` | `mtop.taobao.idle.fast.markdown` |
| 已卖出订单 | `orders` | `mtop.taobao.idle.trade.sold.get` |
| 创建评价 | `rate <item_id> --content ... [--flower]` | `mtop.taobao.idle.rate.create` |
| 小刀列表/开启/关闭 | `groupon-search` / `groupon-open` / `groupon-close` | `mtop.idle.groupon.item.activity.search|open|close` |
| 发布 / 存草稿 | `publish --payload data.json` / `draft-publish --payload data.json` | `mtop.idle.idleitem.publish` / `...draft.publish` |
| 任意 MTOP 调用 | `call <api> <version> '<json>' [--app-key] [--host]` | — |
| 卡密校验（原软件作者服务器） | `kami-check --kami --machine` | `http://8.134.141.126/XianYuApis` |

## 限制（务必先读）

- 接口名 / 版本 / appKey 来自逆向出来的真实字符串；**大多数 data 字段是按接口语义写的最小示例**，
  原软件里完整的字段（尤其 `publish`、`rate.create`、`search` 分页）需要抓包校准，或直接用 `call` 传入真实 data。
- 发布接口的 data 结构见 `apis.publish_payload()`（按原软件内嵌 JSON 模板整理），字段名可能有出入。
- 高频调用会触发风控（滑块 / 登录失效），请控制频率。
- 原作者卡密服务器可能已关闭或变更，`kami-check` 只是复现协议。
- 只用于你自己的账号与授权范围内的自动化。

## 目录结构

```
xianyu_mover/
  mtop.py      MTOP 签名客户端（sign、token 重试、cookie 回写）
  apis.py      接口封装 + ENDPOINTS 表 + publish_payload 模板
  cli.py       命令行
docs/
  API_ENDPOINTS.md   接口清单（api/version/appKey/host/来源）
  RE_NOTES.md        逆向过程与结论
examples/
  quick_start.py     Python 调用示例
  cookies.txt.example
```

## 许可

MIT
