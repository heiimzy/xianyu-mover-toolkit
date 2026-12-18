"""Python 调用示例：读 Cookie → 检查登录态 → 拉商品详情 → 看订单。

运行：XY_COOKIE="cna=...; _m_h5_tk=..." python examples/quick_start.py
"""
import os
import sys

from xianyu_mover import MtopClient, apis, is_success, ret_text


def main() -> int:
    cookie = os.environ.get("XY_COOKIE")
    if not cookie:
        print("请先设置 XY_COOKIE 或把 cookie 写进 cookies.txt")
        return 1

    c = MtopClient(cookie)

    r = apis.login_check(c)
    print("login-check:", r)

    item_id = sys.argv[1] if len(sys.argv) > 1 else "934097917981"
    r = apis.item_detail(c, item_id)
    print("detail ret:", ret_text(r))
    if is_success(r):
        d = r.get("data") or {}
        print("detail data keys:", list(d.keys())[:20])

    r = apis.sold_orders(c, page=1)
    print("orders ret:", ret_text(r))
    if is_success(r):
        print("orders data keys:", list((r.get("data") or {}).keys())[:20])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
