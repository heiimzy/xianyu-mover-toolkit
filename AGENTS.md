# AGENTS.md — 给 Agent 的接入说明

本仓库是「闲鱼搬运助手 v2.1.9」逆向复现的闲鱼 MTOP H5 工具包。Agent 按下面步骤即可使用。

## 30 秒接入

```bash
git clone https://github.com/heiimzy/xianyu-mover-toolkit.git
cd xianyu-mover-toolkit
pip install -r requirements.txt
```

准备 Cookie（三选一）：

```bash
export XY_COOKIE="cna=...; _m_h5_tk=...; _m_h5_tk_enc=...; unb=...; cookie2=...; _tb_token_=...; sgcookie=..."
# 或写到 ./cookies.txt
# 或每次 --cookie "..."
```

自检：

```bash
python -m xianyu_mover.cli login-check --json
```

## CLI 约定

- 所有子命令都支持 `--json`，输出原始 MTOP JSON（`{"ret": [...], "data": {...}}`）
- 退出码：`0` = MTOP `ret` 为 SUCCESS，`1` = FAIL
- Cookie 优先级：`--cookie` > `XY_COOKIE` > `--cookie-file` > `XY_COOKIE_FILE` > `./cookies.txt`
- 全局参数 `--cookie` / `--cookie-file` / `--json` 写在子命令**前面**：
  `python -m xianyu_mover.cli --json detail 123456`

## 命令速查

```bash
python -m xianyu_mover.cli login-check
python -m xianyu_mover.cli detail <item_id>
python -m xianyu_mover.cli feed [--page N]
python -m xianyu_mover.cli search <keyword> [--page N] [--rows N]
python -m xianyu_mover.cli favor [--page N]
python -m xianyu_mover.cli user-items <user_id> [--page N]
python -m xianyu_mover.cli wx-items <user_id>
python -m xianyu_mover.cli orders [--page N]
python -m xianyu_mover.cli rate <item_id> [--content "..."] [--flower]
python -m xianyu_mover.cli downshelf <item_id>
python -m xianyu_mover.cli delete <item_id>
python -m xianyu_mover.cli markdown <item_id> <price_in_cent>
python -m xianyu_mover.cli groupon-search [--status 0|1]
python -m xianyu_mover.cli groupon-open <item_id> [--discount 0.9]
python -m xianyu_mover.cli groupon-close <item_id>
python -m xianyu_mover.cli publish --payload payload.json
python -m xianyu_mover.cli draft-publish --payload payload.json
python -m xianyu_mover.cli call <api> <version> '<json>' [--app-key 34839810] [--host h5api.m.goofish.com] [--path-prefix /h5]
python -m xianyu_mover.cli kami-check --kami <card> --machine <machine_id>
```

## Python 调用

```python
from xianyu_mover import MtopClient, apis

c = MtopClient(open("cookies.txt", encoding="utf-8").read())

r = apis.login_check(c)
r = apis.item_detail(c, "934097917981")          # mtop.taobao.idle.pc.detail
r = apis.search(c, "手机", page=1)
r = apis.sold_orders(c, page=1)
r = apis.downshelf(c, "934097917981")
print(r.get("ret"), list((r.get("data") or {}).keys()))

# 任意接口（data 传 dict 或 JSON 字符串）
r = c.call("mtop.taobao.idle.pc.detail", "1.0", {"itemId": "934097917981"})
```

`MtopClient` 会自动处理 MTOP token 过期（`FAIL_SYS_TOKEN_EXOIRED` / `FAIL_SYS_TOKEN_EMPTY`）：把服务端 Set-Cookie 回写、重新签名重试，最多 2 次。

## 重要注意事项

1. **不要把 Cookie 提交到仓库**（`.gitignore` 已排除 `cookies.txt`）。
2. 接口的 `data` 字段大多是「按语义写的最小示例」，`publish` / `rate` / `search` 等复杂接口的参数可能需抓包校准；
   拿不准时用 `call` 直接传真实 data，或改 `apis.py` 里对应函数。
3. 频率控制：原软件把发布间隔下限设为 5 秒；高频调用会触发滑块或登录失效（`FAIL_SYS_ILLEGAL_ACCESS`）。
4. 卡密校验（`kami-check`）是原作者服务器 `http://8.134.141.126/XianYuApis`，明文 HTTP，可能已不可用。
5. 只用于本人账号、授权范围内的自动化。
6. 详细接口表见 `docs/API_ENDPOINTS.md`，逆向过程见 `docs/RE_NOTES.md`。
