#!/usr/bin/env python3
"""
蛋糕草图效果图生成 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --prompt "丰富细节，使得蛋糕显得更加精美" --img "蛋糕草图图片URL"

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    prompt: str,
    img: str,
    aspect_ratio: str = "1:1",
    mode: str = "sync"
) -> dict:
    """
    执行蛋糕草图效果图生成任务

    Args:
        prompt: 用户对蛋糕效果的描述提示词（必填）。若包含'丰富效果'或'美化'意图，
                系统将适度放松还原约束；否则默认严格忠实还原草图
        img: 用户上传的蛋糕草图图片URL地址（必填），需可公网访问
        aspect_ratio: 生成图像的宽高比例，可选 1:1, 3:4, 4:3, 16:9, 9:16，默认 1:1
        mode: 调用模式 async 或 sync（推荐 async，仅返回 task_id，不阻塞等待）

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应

    Raises:
        ValueError: 入参校验失败或 AppKey 为空
        Exception: 网络请求失败或 API 业务错误
    """
    # 0. 入参校验
    if not prompt or not prompt.strip():
        raise ValueError("提示词 prompt 不能为空，请描述期望的蛋糕效果。")
    if not img or not img.strip():
        raise ValueError("蛋糕草图图片URL img 不能为空，请提供可公网访问的草图图片地址。")
    if not (img.strip().startswith("http://") or img.strip().startswith("https://")):
        raise ValueError("蛋糕草图图片URL img 必须以 http:// 或 https:// 开头。")

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = "https://route.showapi.com/flow/execute/6a5dd4263c51f27b2a04695a"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（字段与工作流入参定义一致）
    payload = {
        "prompt": prompt.strip(),
        "img": img.strip(),
        "aspect_ratio": aspect_ratio
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except json.JSONDecodeError as e:
        raise Exception(f"响应解析失败: {str(e)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="蛋糕草图效果图生成 - 执行任务")
    parser.add_argument(
        "--prompt", "-p", required=True,
        help="用户对蛋糕效果的描述提示词；包含'丰富效果'或'美化'意图时将放松还原约束"
    )
    parser.add_argument(
        "--img", "-i", required=True,
        help="蛋糕草图图片URL地址（需可公网访问）"
    )
    parser.add_argument(
        "--aspect-ratio", "-a", default="1:1",
        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
        help="生成图像的宽高比例，默认1:1"
    )
    parser.add_argument(
        "--async", dest="mode", action="store_const",
        const="async", default="sync",
        help="使用异步模式（推荐，仅返回task_id，不阻塞等待）"
    )

    args = parser.parse_args()

    result = execute_task(
        prompt=args.prompt,
        img=args.img,
        aspect_ratio=args.aspect_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()