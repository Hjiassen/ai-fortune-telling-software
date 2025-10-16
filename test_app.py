#!/usr/bin/env python3
"""
测试应用是否正常运行
"""

import requests
import time

def test_app():
    """测试应用"""
    try:
        # 等待应用启动
        print("等待应用启动...")
        time.sleep(3)
        
        # 测试主页
        response = requests.get("http://localhost:8000", timeout=10)
        if response.status_code == 200:
            print("✅ 应用启动成功！")
            print(f"状态码: {response.status_code}")
            print(f"响应长度: {len(response.text)} 字符")
            
            # 检查是否包含关键内容
            if "AI 生辰八字算命系统" in response.text:
                print("✅ 页面内容正确")
            else:
                print("❌ 页面内容异常")
                
            # 测试 API 文档
            api_response = requests.get("http://localhost:8000/docs", timeout=10)
            if api_response.status_code == 200:
                print("✅ API 文档可访问")
            else:
                print("❌ API 文档不可访问")
                
        else:
            print(f"❌ 应用启动失败，状态码: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到应用，请检查是否已启动")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    test_app()
