"""闲鱼搬运助手 v2.1.9 涉及到的 MTOP 接口封装（按功能分组）。

说明：
- 接口名 / 版本 / appKey 都来自逆向（脱壳后 dump 里的 URL 字符串），是原软件真实使用的。
- 请求体（data）字段是按接口语义写的「最小示例」，原软件里完整的字段
  （尤其 publish / rate.create / search 的分页参数）建议用抓包或 `mtop.call()` 传入真实 data 校准。
- 每个函数返回 MTOP 原始 JSON（dict），用 `is_success()` 判断成功。
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from .mtop import MtopClient, H5_HOST, ACS_HOST

APPKEY_H5 = "34839810"      # 闲鱼 H5
APPKEY_TAOBAO = "12574478"  # 淘宝 H5（feed / acs 接口用）

# api -> (version, app_key, host)
ENDPOINTS: Dict[str, tuple] = {
    # 采集 / 浏览
    "detail":        ("mtop.taobao.idle.pc.detail", "1.0", APPKEY_H5, H5_HOST),
    "feed":          ("mtop.taobao.idlehome.home.webpc.feed", "1.0", APPKEY_TAOBAO, H5_HOST),
    "search":        ("mtop.taobao.idlemtopsearch.pc.search", "1.0", APPKEY_H5, H5_HOST),
    "favor_list":    ("mtop.taobao.idle.web.favor.item.list", "1.0", APPKEY_H5, H5_HOST),
    "user_items":    ("mtop.taobao.idle.wx.user.publish.items", "9.3/2.0", APPKEY_TAOBAO, ACS_HOST),
    "wx_item_list":  ("mtop.idle.wx.xyh.item.list", "1.0/2.0", APPKEY_TAOBAO, ACS_HOST),
    "wx_detail":     ("mtop.taobao.idle.weixin.detail", "1.0/2.0", APPKEY_TAOBAO, ACS_HOST),
    "rule_config":   ("mtop.taobao.idle.rule.config", "2.0/2.0", APPKEY_TAOBAO, ACS_HOST),
    "user_head":     ("mtop.taobao.idle.web.user.page.head", "1.0", APPKEY_H5, H5_HOST),
    "user_nav":      ("mtop.taobao.idle.web.user.page.nav", "1.0", APPKEY_H5, H5_HOST),
    # 商品管理
    "downshelf":     ("mtop.taobao.idle.item.downshelf", "2.0", APPKEY_H5, H5_HOST),
    "delete_item":   ("com.taobao.idle.item.delete", "1.1", APPKEY_H5, H5_HOST),
    "fast_markdown": ("mtop.taobao.idle.fast.markdown", "1.0", APPKEY_H5, H5_HOST),
    # 订单 / 评价
    "sold_orders":   ("mtop.taobao.idle.trade.sold.get", "4.0", APPKEY_H5, H5_HOST),
    "rate_create":   ("mtop.taobao.idle.rate.create", "4.0", APPKEY_H5, H5_HOST),
    "red_flower":    ("mtop.taobao.idlemessage.red.flower", "1.0", APPKEY_H5, H5_HOST),
    # 小刀（砍价活动）
    "groupon_search": ("mtop.idle.groupon.item.activity.search", "1.0", APPKEY_H5, H5_HOST),
    "groupon_open":   ("mtop.idle.groupon.item.activity.open", "1.0", APPKEY_H5, H5_HOST),
    "groupon_close":  ("mtop.idle.groupon.item.activity.close", "1.0", APPKEY_H5, H5_HOST),
    # 发布 / 草稿
    "publish":        ("mtop.idle.idleitem.publish", "1.0", APPKEY_H5, H5_HOST),
    "draft_publish":  ("mtop.idle.idleitem.draft.publish", "1.0", APPKEY_H5, H5_HOST),
}


def call_ep(client: MtopClient, key: str, data: Optional[Dict[str, Any]] = None,
            extra_params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """按 ENDPOINTS 表的别名调用接口。"""
    api, ver, app_key, host = ENDPOINTS[key]
    extra: Dict[str, str] = {"sessionOption": "AutoLoginOnly"}
    if extra_params:
        extra.update(extra_params)
    return client.call(api, ver, data if data is not None else {}, app_key=app_key,
                       host=host, path_prefix="/h5", extra_params=extra)


# ---------------------------------------------------------------------------
# 账号 / 登录态
# ---------------------------------------------------------------------------
def login_check(client: MtopClient) -> Dict[str, Any]:
    """检查 Cookie 是否仍登录：passport.goofish.com/newlogin/hasLogin.do"""
    r = client.session.get(
        "https://passport.goofish.com/newlogin/hasLogin.do",
        params={"appName": "xianyu", "fromSite": "77"},
        timeout=client.timeout,
    )
    try:
        return r.json()
    except Exception:  # noqa: BLE001
        return {"_status": r.status_code, "_text": r.text[:300]}


# ---------------------------------------------------------------------------
# 采集
# ---------------------------------------------------------------------------
def item_detail(client: MtopClient, item_id: str) -> Dict[str, Any]:
    """商品详情：mtop.taobao.idle.pc.detail"""
    return call_ep(client, "detail", {"itemId": str(item_id)})


def home_feed(client: MtopClient, page: int = 1) -> Dict[str, Any]:
    """随机采集「猜你喜欢」：mtop.taobao.idlehome.home.webpc.feed"""
    return call_ep(client, "feed", {"page": page})


def search(client: MtopClient, keyword: str, page: int = 1, rows: int = 30) -> Dict[str, Any]:
    """搜索采集：mtop.taobao.idlemtopsearch.pc.search"""
    return call_ep(client, "search", {
        "keyword": keyword, "page": page, "rows": rows,
        "sortValue": "", "filterValue": "",
    })


def favor_list(client: MtopClient, page: int = 1) -> Dict[str, Any]:
    """我的收藏：mtop.taobao.idle.web.favor.item.list"""
    return call_ep(client, "favor_list", {"page": page})


def user_items(client: MtopClient, user_id: str, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
    """用户发布的商品列表（店铺采集）：mtop.taobao.idle.wx.user.publish.items"""
    return call_ep(client, "user_items", {
        "userId": str(user_id), "pageNumber": page, "pageSize": page_size,
    })


def wx_item_list(client: MtopClient, user_id: str, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
    """微信侧商品列表：mtop.idle.wx.xyh.item.list"""
    return call_ep(client, "wx_item_list", {
        "userId": str(user_id), "pageNumber": page, "pageSize": page_size,
    })


# ---------------------------------------------------------------------------
# 商品管理
# ---------------------------------------------------------------------------
def downshelf(client: MtopClient, item_id: str) -> Dict[str, Any]:
    """下架商品：mtop.taobao.idle.item.downshelf"""
    return call_ep(client, "downshelf", {"itemId": str(item_id)})


def delete_item(client: MtopClient, item_id: str) -> Dict[str, Any]:
    """删除商品：com.taobao.idle.item.delete"""
    return call_ep(client, "delete_item", {"itemId": str(item_id)})


def fast_markdown(client: MtopClient, item_id: str, price_in_cent: int) -> Dict[str, Any]:
    """快速降价：mtop.taobao.idle.fast.markdown（price 单位：分）"""
    return call_ep(client, "fast_markdown", {"itemId": str(item_id), "priceInCent": int(price_in_cent)})


# ---------------------------------------------------------------------------
# 订单 / 评价
# ---------------------------------------------------------------------------
def sold_orders(client: MtopClient, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
    """已卖出订单：mtop.taobao.idle.trade.sold.get"""
    return call_ep(client, "sold_orders", {"pageNumber": page, "pageSize": page_size})


def create_rate(client: MtopClient, item_id: str, content: str = "宝贝很好，感谢",
                red_flower: bool = False) -> Dict[str, Any]:
    """创建评价：mtop.taobao.idle.rate.create（red_flower=True 时附带小红花）"""
    data: Dict[str, Any] = {"itemId": str(item_id), "rateContent": content, "rateType": 0}
    if red_flower:
        data["sendRedFlower"] = True
    return call_ep(client, "rate_create", data)


# ---------------------------------------------------------------------------
# 小刀（砍价）
# ---------------------------------------------------------------------------
def groupon_search(client: MtopClient, status: Optional[int] = None) -> Dict[str, Any]:
    """小刀活动列表：mtop.idle.groupon.item.activity.search（status: 0 未开启 / 1 已开启）"""
    data: Dict[str, Any] = {}
    if status is not None:
        data["status"] = status
    return call_ep(client, "groupon_search", data)


def groupon_open(client: MtopClient, item_id: str, discount: Optional[str] = None,
                 allow_discount: bool = False) -> Dict[str, Any]:
    """开启小刀：mtop.idle.groupon.item.activity.open"""
    data: Dict[str, Any] = {"itemId": str(item_id), "allowDiscount": allow_discount}
    if discount is not None:
        data["discount"] = str(discount)
    return call_ep(client, "groupon_open", data)


def groupon_close(client: MtopClient, item_id: str) -> Dict[str, Any]:
    """关闭小刀：mtop.idle.groupon.item.activity.close"""
    return call_ep(client, "groupon_close", {"itemId": str(item_id)})


# ---------------------------------------------------------------------------
# 发布 / 草稿（data 结构按原软件字符串里的模板整理，字段需按抓包校准）
# ---------------------------------------------------------------------------
def publish_payload(title: str, desc: str, images: list, price_in_cent: int,
                    orig_price_in_cent: int = 0, quantity: int = 1,
                    cat_id: str = "50023914", cat_name: str = "其他闲置",
                    channel_cate_id: str = "201459411",
                    division_id: str = "310000", unique_code: str = "") -> Dict[str, Any]:
    """构造 mtop.idle.idleitem.publish 的 data（参考原软件内嵌的 JSON 模板）。"""
    return {
        "itemDO": {
            "freebies": False,
            "itemTypeStr": "b",
            "quantity": str(quantity),
            "simpleItem": "true",
            "imageInfoDOList": [{"url": u} for u in images],
            "itemTextDTO": {"desc": desc, "title": title, "titleDescSeparate": False},
            "itemLabelExtList": [],
            "itemProperties": [],
            "itemPriceDTO": {"origPriceInCent": str(orig_price_in_cent), "priceInCent": str(price_in_cent)},
            "userRightsProtocols": [],
            "itemPostFeeDTO": {"canFreeShipping": True, "supportFreight": True, "onlyTakeSelf": False},
            "itemAddrDTO": {"divisionId": division_id, "gps": "", "poiId": "", "poiName": ""},
            "itemSkuList": [],
            "defaultPrice": False,
            "itemCatDTO": {"catId": cat_id, "catName": cat_name, "channelCatId": channel_cate_id},
            "uniqueCode": unique_code or "main_publish_item",
        },
        "sourceId": "main_publish_item",
        "bizcode": "pcMainPublish",
        "publishScene": "mainPublish",
    }


def publish(client: MtopClient, payload: Dict[str, Any]) -> Dict[str, Any]:
    """发布商品：mtop.idle.idleitem.publish"""
    return call_ep(client, "publish", payload, {"spm_cnt": "a21ybx.publish.0.0"})


def draft_publish(client: MtopClient, payload: Dict[str, Any]) -> Dict[str, Any]:
    """存入草稿：mtop.idle.idleitem.draft.publish"""
    return call_ep(client, "draft_publish", payload, {"spm_cnt": "a21ybx.publish.0.0"})


# ---------------------------------------------------------------------------
# 卡密校验（原软件作者服务器，明文 HTTP）
# ---------------------------------------------------------------------------
def kami_check(kami: str, machine: str, dai: str = "", isdkbb: str = "0") -> Dict[str, Any]:
    """复现原软件的卡密校验请求：POST http://8.134.141.126/XianYuApis

    请求体: {"Kami": 卡密, "machine": 机器码, "time": 时间戳, "dai": "", "isdkbb": 多开类型}
    响应字段: code / data / time / NowTime / unlimitedMachine
    """
    import time as _time
    import requests

    payload = {"Kami": kami, "machine": machine, "time": str(int(_time.time())),
               "dai": dai, "isdkbb": isdkbb}
    r = requests.post("http://8.134.141.126/XianYuApis", json=payload, timeout=15, headers={
        "User-Agent": ("Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/534.57.2 "
                       "(KHTML, like Gecko) Version/5.1.7 Safari/534.57.2"),
        "Content-Type": "application/json; charset=utf-8",
    })
    try:
        return r.json()
    except Exception:  # noqa: BLE001
        return {"_status": r.status_code, "_text": r.text[:300]}
