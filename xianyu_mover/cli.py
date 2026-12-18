"""命令行入口：python -m xianyu_mover.cli <command> ...

Cookie 来源（按优先级）：
  1. --cookie "k=v; k=v"
  2. 环境变量 XY_COOKIE
  3. --cookie-file <path>  或  环境变量 XY_COOKIE_FILE
  4. 当前目录 cookies.txt
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Optional

from . import apis
from .mtop import MtopClient, is_success, ret_text


def _load_cookie(args: argparse.Namespace) -> str:
    if getattr(args, "cookie", None):
        return args.cookie
    env = os.environ.get("XY_COOKIE")
    if env:
        return env
    path = getattr(args, "cookie_file", None) or os.environ.get("XY_COOKIE_FILE") or "cookies.txt"
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    sys.exit("没有 Cookie：用 --cookie / XY_COOKIE / --cookie-file / cookies.txt 提供")


def _out(resp: Any, as_json: bool) -> int:
    if as_json:
        print(json.dumps(resp, ensure_ascii=False, indent=2))
    else:
        ok = is_success(resp)
        print(("SUCCESS " if ok else "FAIL ") + ret_text(resp))
        data = resp.get("data") if isinstance(resp, dict) else None
        if data is not None:
            text = json.dumps(data, ensure_ascii=False)
            print(text[:3000] + ("..." if len(text) > 3000 else ""))
    return 0 if is_success(resp) else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="xianyu_mover",
                                description="闲鱼搬运助手 v2.1.9 逆向复现 CLI（MTOP H5）")
    p.add_argument("--cookie", help="Cookie 字符串（k=v; k=v）")
    p.add_argument("--cookie-file", help="Cookie 文件路径")
    p.add_argument("--json", action="store_true", help="输出完整 JSON")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("login-check", help="检查 Cookie 登录态")

    sp = sub.add_parser("detail", help="商品详情")
    sp.add_argument("item_id")

    sp = sub.add_parser("feed", help="首页/猜你喜欢 feed")
    sp.add_argument("--page", type=int, default=1)

    sp = sub.add_parser("search", help="搜索商品")
    sp.add_argument("keyword")
    sp.add_argument("--page", type=int, default=1)
    sp.add_argument("--rows", type=int, default=30)

    sp = sub.add_parser("favor", help="我的收藏")
    sp.add_argument("--page", type=int, default=1)

    sp = sub.add_parser("user-items", help="用户发布的商品（店铺采集）")
    sp.add_argument("user_id")
    sp.add_argument("--page", type=int, default=1)
    sp.add_argument("--page-size", type=int, default=20)

    sp = sub.add_parser("wx-items", help="微信侧商品列表")
    sp.add_argument("user_id")
    sp.add_argument("--page", type=int, default=1)

    sp = sub.add_parser("orders", help="已卖出订单")
    sp.add_argument("--page", type=int, default=1)
    sp.add_argument("--page-size", type=int, default=20)

    sp = sub.add_parser("rate", help="创建评价")
    sp.add_argument("item_id")
    sp.add_argument("--content", default="宝贝很好，感谢")
    sp.add_argument("--flower", action="store_true", help="附带小红花")

    sp = sub.add_parser("downshelf", help="下架商品")
    sp.add_argument("item_id")

    sp = sub.add_parser("delete", help="删除商品")
    sp.add_argument("item_id")

    sp = sub.add_parser("markdown", help="快速降价")
    sp.add_argument("item_id")
    sp.add_argument("price_in_cent", type=int)

    sp = sub.add_parser("groupon-search", help="小刀活动列表")
    sp.add_argument("--status", type=int, default=None)

    sp = sub.add_parser("groupon-open", help="开启小刀")
    sp.add_argument("item_id")
    sp.add_argument("--discount", default=None)

    sp = sub.add_parser("groupon-close", help="关闭小刀")
    sp.add_argument("item_id")

    sp = sub.add_parser("publish", help="发布商品（data 来自 --payload JSON 文件）")
    sp.add_argument("--payload", required=True, help="publish data 的 JSON 文件")

    sp = sub.add_parser("draft-publish", help="存入草稿（--payload JSON 文件）")
    sp.add_argument("--payload", required=True)

    sp = sub.add_parser("call", help="通用 MTOP 调用")
    sp.add_argument("api")
    sp.add_argument("version", nargs="?", default="1.0")
    sp.add_argument("data", nargs="?", default="{}", help="JSON 字符串")
    sp.add_argument("--app-key", default="34839810")
    sp.add_argument("--host", default="h5api.m.goofish.com")
    sp.add_argument("--path-prefix", default="/h5")

    sp = sub.add_parser("kami-check", help="复现卡密校验请求（作者服务器）")
    sp.add_argument("--kami", required=True)
    sp.add_argument("--machine", required=True)
    sp.add_argument("--dai", default="")
    sp.add_argument("--isdkbb", default="0")

    return p


def main(argv: Optional[list] = None) -> int:
    args = build_parser().parse_args(argv)

    if args.cmd == "kami-check":
        resp = apis.kami_check(args.kami, args.machine, args.dai, args.isdkbb)
        print(json.dumps(resp, ensure_ascii=False, indent=2))
        return 0

    client = MtopClient(_load_cookie(args))
    c = args.cmd
    if c == "login-check":
        resp = apis.login_check(client)
        print(json.dumps(resp, ensure_ascii=False, indent=2))
        return 0
    if c == "detail":
        return _out(apis.item_detail(client, args.item_id), args.json)
    if c == "feed":
        return _out(apis.home_feed(client, args.page), args.json)
    if c == "search":
        return _out(apis.search(client, args.keyword, args.page, args.rows), args.json)
    if c == "favor":
        return _out(apis.favor_list(client, args.page), args.json)
    if c == "user-items":
        return _out(apis.user_items(client, args.user_id, args.page, args.page_size), args.json)
    if c == "wx-items":
        return _out(apis.wx_item_list(client, args.user_id, args.page), args.json)
    if c == "orders":
        return _out(apis.sold_orders(client, args.page, args.page_size), args.json)
    if c == "rate":
        return _out(apis.create_rate(client, args.item_id, args.content, args.flower), args.json)
    if c == "downshelf":
        return _out(apis.downshelf(client, args.item_id), args.json)
    if c == "delete":
        return _out(apis.delete_item(client, args.item_id), args.json)
    if c == "markdown":
        return _out(apis.fast_markdown(client, args.item_id, args.price_in_cent), args.json)
    if c == "groupon-search":
        return _out(apis.groupon_search(client, args.status), args.json)
    if c == "groupon-open":
        return _out(apis.groupon_open(client, args.item_id, args.discount), args.json)
    if c == "groupon-close":
        return _out(apis.groupon_close(client, args.item_id), args.json)
    if c in ("publish", "draft-publish"):
        with open(args.payload, "r", encoding="utf-8") as fh:
            payload = json.load(fh)
        fn = apis.publish if c == "publish" else apis.draft_publish
        return _out(fn(client, payload), args.json)
    if c == "call":
        data: Any = args.data
        try:
            data = json.loads(args.data)
        except Exception:  # noqa: BLE001
            pass
        return _out(client.call(args.api, args.version, data, app_key=args.app_key,
                                host=args.host, path_prefix=args.path_prefix), args.json)

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
