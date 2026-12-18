"""MTOP H5 客户端（闲鱼 goofish）。

复现自「闲鱼搬运助手 v2.1.9」的 HTTP 调用方式：
  POST https://h5api.m.goofish.com/h5/<api>/<version>/
       ?jsv=2.7.2&appKey=<appKey>&t=<ms>&sign=<md5>&api=<api>&v=<version>
       &type=originaljson&accountSite=xianyu&dataType=json&timeout=20000
  body: data=<json>

  sign = md5(token + "&" + t + "&" + appKey + "&" + data)
  token = Cookie 里 _m_h5_tk 的下划线前半段

token 过期/为空时，MTOP 会把新的 _m_h5_tk 写进 Set-Cookie，重新签名重试即可。
"""
from __future__ import annotations

import hashlib
import json
import time
from typing import Any, Dict, Optional, Union

import requests

DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
H5_HOST = "h5api.m.goofish.com"
ACS_HOST = "acs.m.goofish.com"
GW_HOST = "acs.m.taobao.com"

_COOKIE_KEYS_KEEP = (
    "_m_h5_tk", "_m_h5_tk_enc", "unb", "sgcookie", "cookie2", "cna",
    "_tb_token_", "havana_lgc2_77", "havana_lgc2", "t", "sn", "uc1",
)

_TOKEN_ERR_MARKS = ("TOKEN_EXOIRED", "TOKEN_EMPTY", "TOKEN_EXPIRED", "SESSION_EXPIRED")


class MtopError(RuntimeError):
    """MTOP 调用失败（ret 非 SUCCESS）。"""


def parse_cookies(cookies: Union[str, Dict[str, str]]) -> Dict[str, str]:
    """把 "k=v; k2=v2" 或 dict 统一成 dict。"""
    if isinstance(cookies, dict):
        return {str(k): str(v) for k, v in cookies.items() if v is not None}
    out: Dict[str, str] = {}
    for item in str(cookies).strip().split(";"):
        item = item.strip()
        if not item or "=" not in item:
            continue
        k, v = item.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def is_success(resp: Any) -> bool:
    """MTOP 响应是否成功（ret[0] 以 SUCCESS:: 开头）。"""
    if not isinstance(resp, dict):
        return False
    ret = resp.get("ret") or []
    if isinstance(ret, str):
        ret = [ret]
    return any(str(x).upper().startswith("SUCCESS") for x in ret)


def ret_text(resp: Any) -> str:
    if not isinstance(resp, dict):
        return str(resp)
    ret = resp.get("ret") or []
    if isinstance(ret, str):
        ret = [ret]
    return " | ".join(str(x) for x in ret)


class MtopClient:
    """带 MTOP 签名的 HTTP 客户端。"""

    def __init__(self, cookies: Union[str, Dict[str, str]], timeout: float = 20.0,
                 user_agent: str = DEFAULT_UA):
        self.cookies: Dict[str, str] = parse_cookies(cookies)
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept": "application/json",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Origin": "https://www.goofish.com",
            "Referer": "https://www.goofish.com/",
            "Content-Type": "application/x-www-form-urlencoded",
        })
        for k, v in self.cookies.items():
            self.session.cookies.set(k, v, domain=".goofish.com", path="/")
        self.last_response: Optional[requests.Response] = None

    # -- cookie / token -------------------------------------------------
    def token(self) -> str:
        v = self.cookies.get("_m_h5_tk", "")
        if not v:
            try:
                v = self.session.cookies.get("_m_h5_tk", "")
            except Exception:
                v = ""
        return str(v).split("_")[0]

    def _sync_cookies(self) -> None:
        """把服务端 Set-Cookie 回写进 self.cookies（主要是 _m_h5_tk）。"""
        for c in self.session.cookies:
            if c.name in _COOKIE_KEYS_KEEP:
                self.cookies[c.name] = c.value

    def cookie_header(self) -> str:
        return "; ".join(f"{k}={v}" for k, v in self.cookies.items())

    # -- core -----------------------------------------------------------
    def call(self, api: str, version: str = "1.0",
             data: Optional[Union[Dict[str, Any], str]] = None,
             app_key: str = "34839810", host: str = H5_HOST,
             path_prefix: str = "/h5", extra_params: Optional[Dict[str, str]] = None,
             retry: int = 2, timeout: Optional[float] = None) -> Dict[str, Any]:
        """调用一个 MTOP API，返回解析后的 JSON（dict）。

        token 失效/为空时自动重签重试（最多 retry 次）。
        """
        if data is None:
            data = {}
        if isinstance(data, str):
            data_str = data
        else:
            data_str = json.dumps(data, ensure_ascii=False, separators=(",", ":"))

        url = f"https://{host}{path_prefix}/{api}/{version}/"
        resp: Optional[Dict[str, Any]] = None
        for attempt in range(retry + 1):
            t = str(int(time.time() * 1000))
            sign = hashlib.md5(
                f"{self.token()}&{t}&{app_key}&{data_str}".encode("utf-8")
            ).hexdigest()
            params: Dict[str, str] = {
                "jsv": "2.7.2",
                "appKey": app_key,
                "t": t,
                "sign": sign,
                "api": api,
                "v": version,
                "type": "originaljson",
                "accountSite": "xianyu",
                "dataType": "json",
                "timeout": "20000",
            }
            if extra_params:
                params.update({k: str(v) for k, v in extra_params.items()})

            r = self.session.post(
                url, params=params, data={"data": data_str},
                timeout=timeout or self.timeout,
            )
            self.last_response = r
            try:
                resp = r.json()
            except Exception as exc:  # noqa: BLE001
                raise MtopError(f"{api}: 响应不是 JSON (HTTP {r.status_code}) {r.text[:200]}") from exc

            rt = ret_text(resp).upper()
            if attempt < retry and any(m in rt for m in _TOKEN_ERR_MARKS):
                self._sync_cookies()
                continue
            self._sync_cookies()
            break
        return resp  # type: ignore[return-value]

    def call_or_raise(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        """同 call()，但 ret 不是 SUCCESS 时抛 MtopError。"""
        resp = self.call(*args, **kwargs)
        if not is_success(resp):
            raise MtopError(f"{args[0] if args else kwargs.get('api')}: {ret_text(resp)}")
        return resp

    def get_timestamp(self) -> int:
        """取淘宝服务器时间戳（毫秒）。"""
        resp = self.call("mtop.common.getTimestamp", "1.0", {}, app_key="12574478",
                         host=GW_HOST, path_prefix="/gw")
        try:
            return int(resp["data"]["t"])  # type: ignore[index]
        except Exception:  # noqa: BLE001
            return int(time.time() * 1000)
