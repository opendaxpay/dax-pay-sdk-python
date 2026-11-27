"""请求签名新口径单测：HTTP方法大写 + "\\n" + 请求路径 + "\\n" + 旧待签串

对照 _doc/design/sdk-contract.md 与 plus Java SDK 的 PaySignPathTest。
旧口径黄金向量（test_golden_vector.py）保持原样通过。
"""
from __future__ import annotations

import unittest

from daxpay_open_sdk.rsa import rsa_sign, rsa_verify
from daxpay_open_sdk.sign import build_legacy_sign_str, build_sign_str
from tests.vectors import PRIVATE_KEY, PUBLIC_KEY

JSON = '{"mchNo":"M200000001","bizOrderNo":"ORDER1","amount":"101"}'


class SignPathTest(unittest.TestCase):
    """请求签名绑定方法与路径"""

    def test_binds_method_and_path(self) -> None:
        """方法自动转大写，路径原样参与，前缀旧待签串"""
        old_sign_str = build_legacy_sign_str(JSON)
        self.assertEqual(
            "POST\n/unipay/pay\n" + old_sign_str,
            build_sign_str(JSON, "POST", "/unipay/pay"),
        )
        self.assertEqual(
            "POST\n/unipay/pay\n" + old_sign_str,
            build_sign_str(JSON, "post", "/unipay/pay"),
        )

    def test_rsa_sign_and_verify_with_new_sign_str(self) -> None:
        """RSA 签名/验签以完整新口径待签串为准"""
        sign_str = build_sign_str(JSON, "POST", "/unipay/pay")
        sign = rsa_sign(sign_str, PRIVATE_KEY)
        self.assertTrue(rsa_verify(sign_str, sign, PUBLIC_KEY))

    def test_falls_back_when_method_or_path_blank(self) -> None:
        """方法/路径为空时退化为旧口径（响应验签与过渡期回退使用）"""
        old_sign_str = build_legacy_sign_str(JSON)
        self.assertEqual(old_sign_str, build_sign_str(JSON, None, "/unipay/pay"))
        self.assertEqual(old_sign_str, build_sign_str(JSON, "POST", " "))
        self.assertEqual(old_sign_str, build_sign_str(JSON))


if __name__ == "__main__":
    unittest.main()
