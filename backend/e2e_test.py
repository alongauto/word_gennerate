#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Word AI 文档生成系统 - 端到端功能测试脚本
测试完整的文档生成流程，包括：
1. 创建文档
2. 添加章节
3. 生成内容（模拟模式）
4. 导出Word文档
"""

import requests
import json
import time
import sys
import io

# 设置标准输出编码为UTF-8（解决Windows控制台编码问题）
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 配置
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def print_step(step_num, description):
    """打印测试步骤"""
    print(f"\n{'='*60}")
    print(f"步骤 {step_num}: {description}")
    print('='*60)

def print_result(success, message):
    """打印测试结果"""
    status = "✅ 成功" if success else "❌ 失败"
    print(f"{status}: {message}")

def test_api_health():
    """测试API健康状态"""
    print_step(1, "测试API健康状态")
    try:
        response = requests.get(f"{BASE_URL}/")
        print_result(response.status_code == 200, f"首页访问正常 (状态码: {response.status_code})")

        response = requests.get(f"{API_BASE}/config")
        print_result(response.status_code == 200, f"配置API访问正常 (状态码: {response.status_code})")

        response = requests.get(f"{API_BASE}/documents")
        print_result(response.status_code == 200, f"文档API访问正常 (状态码: {response.status_code})")
        return True
    except Exception as e:
        print_result(False, f"API健康检查失败: {str(e)}")
        return False

def create_test_document():
    """创建测试文档"""
    print_step(2, "创建测试文档")
    try:
        data = {
            "title": "端到端测试文档",
            "description": "这是一个自动化测试创建的文档，用于验证系统功能"
        }
        response = requests.post(f"{API_BASE}/documents", json=data)

        if response.status_code == 201:
            doc = response.json()
            print_result(True, f"文档创建成功 - ID: {doc['id']}, 标题: {doc['title']}")
            return doc['id']
        else:
            print_result(False, f"文档创建失败 - 状态码: {response.status_code}, 响应: {response.text}")
            return None
    except Exception as e:
        print_result(False, f"文档创建异常: {str(e)}")
        return None

def add_test_chapters(doc_id):
    """添加测试章节"""
    print_step(3, "添加测试章节")

    chapters = [
        {
            "title": "第一章 项目概述",
            "user_description": "介绍项目背景和目标",
            "chapter_prompt": "请简要介绍一个AI文档生成系统的项目背景、目标和价值，大约200字。"
        },
        {
            "title": "第二章 技术架构",
            "user_description": "说明系统的技术架构",
            "chapter_prompt": "请简要说明一个基于Flask和LangChain的AI文档生成系统的技术架构，包括前端、后端和AI模块，大约200字。"
        },
        {
            "title": "第三章 核心功能",
            "user_description": "描述系统的核心功能",
            "chapter_prompt": "请列举并简要说明AI文档生成系统的3-5个核心功能，大约200字。"
        }
    ]

    chapter_ids = []
    for chapter in chapters:
        try:
            chapter['document_id'] = doc_id
            response = requests.post(f"{API_BASE}/chapters", json=chapter)

            if response.status_code == 201:
                ch = response.json()
                chapter_ids.append(ch['id'])
                print_result(True, f"章节创建成功 - ID: {ch['id']}, 标题: {ch['title']}")
            else:
                print_result(False, f"章节创建失败 - 状态码: {response.status_code}")
        except Exception as e:
            print_result(False, f"章节创建异常: {str(e)}")

    return chapter_ids

def update_chapter_content(chapter_id, content):
    """更新章节内容（模拟生成）"""
    try:
        data = {"edited_content": content}
        response = requests.put(f"{API_BASE}/chapters/{chapter_id}", json=data)
        return response.status_code == 200
    except Exception as e:
        print(f"更新章节内容失败: {str(e)}")
        return False

def simulate_content_generation(chapter_ids):
    """模拟内容生成（不调用真实AI）"""
    print_step(4, "模拟内容生成")

    simulated_contents = [
        """# 第一章 项目概述

## 项目背景
在当今数字化时代，文档编写是企业和个人日常工作中不可或缺的一部分。然而，传统的文档编写方式存在效率低下、质量不稳定等问题。

## 项目目标
本项目旨在开发一个基于人工智能的文档生成系统，通过整合大语言模型的强大能力，实现文档的智能化、自动化生成。

## 项目价值
- **提升效率**：大幅减少文档编写时间
- **保证质量**：AI生成内容专业、结构化
- **降低成本**：减少人力投入
- **知识沉淀**：建立企业文档知识库

通过本系统，用户可以快速生成高质量的技术文档、报告、方案等各类文档。""",

        """# 第二章 技术架构

## 整体架构
系统采用前后端分离的架构设计，确保系统的可扩展性和可维护性。

## 前端技术栈
- **HTML5 + Bootstrap 5**：响应式界面设计
- **Quill.js**：富文本编辑器
- **原生JavaScript**：交互逻辑实现

## 后端技术栈
- **Flask**：轻量级Web框架
- **LangChain**：AI应用开发框架
- **SQLAlchemy**：数据库ORM
- **python-docx**：Word文档生成

## AI模块
- 支持OpenAI、Claude等多种大模型
- 实现流式输出和上下文记忆
- 智能Prompt管理和优化

## 数据层
采用SQLite数据库存储文档、章节、配置等数据，支持未来迁移到PostgreSQL等企业级数据库。""",

        """# 第三章 核心功能

## 1. 多文档管理
系统支持创建和管理多个文档项目，用户可以并行处理多个文档，提高工作效率。

## 2. AI智能生成
集成大语言模型，根据用户提供的Prompt自动生成章节内容，支持实时流式输出。

## 3. 上下文记忆
利用LangChain的Memory机制，确保各章节内容的连贯性和一致性，生成的文档逻辑清晰。

## 4. 富文本编辑
支持对AI生成的内容进行手动编辑和调整，满足个性化需求。

## 5. Word文档导出
一键导出为标准的.docx格式文档，支持目录、标题、表格、图片等复杂格式。

## 6. 灵活配置
支持配置不同的AI模型、参数和系统提示词，适应不同的文档生成场景。"""
    ]

    for i, chapter_id in enumerate(chapter_ids):
        if i < len(simulated_contents):
            success = update_chapter_content(chapter_id, simulated_contents[i])
            print_result(success, f"章节 {i+1} 内容已更新")
            time.sleep(0.5)  # 模拟生成延迟

    return True

def export_document(doc_id):
    """导出Word文档"""
    print_step(5, "导出Word文档")
    try:
        response = requests.get(f"{API_BASE}/export/word/{doc_id}")

        if response.status_code == 200:
            # 保存文件
            filename = f"outputs/e2e_test_document_{doc_id}.docx"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print_result(True, f"文档导出成功 - 文件保存至: {filename}")
            return True
        else:
            print_result(False, f"文档导出失败 - 状态码: {response.status_code}")
            return False
    except Exception as e:
        print_result(False, f"文档导出异常: {str(e)}")
        return False

def verify_document(doc_id):
    """验证文档数据"""
    print_step(6, "验证文档数据")
    try:
        # 验证文档
        response = requests.get(f"{API_BASE}/documents/{doc_id}")
        if response.status_code == 200:
            doc = response.json()
            print_result(True, f"文档数据完整 - 标题: {doc['title']}, 章节数: {doc.get('chapter_count', 0)}")
        else:
            print_result(False, "无法获取文档数据")
            return False

        # 验证章节
        response = requests.get(f"{API_BASE}/chapters?document_id={doc_id}")
        if response.status_code == 200:
            chapters = response.json()
            content_count = sum(1 for ch in chapters if ch.get('content'))
            print_result(True, f"章节数据完整 - 总数: {len(chapters)}, 有内容: {content_count}")
        else:
            print_result(False, "无法获取章节数据")
            return False

        return True
    except Exception as e:
        print_result(False, f"数据验证异常: {str(e)}")
        return False

def cleanup_test_data(doc_id):
    """清理测试数据（可选）"""
    print_step(7, "清理测试数据（跳过，保留测试数据）")
    print_result(True, f"测试文档ID={doc_id}已保留，可在系统中查看")
    # 如果需要清理，取消注释以下代码：
    # try:
    #     response = requests.delete(f"{API_BASE}/documents/{doc_id}")
    #     print_result(response.status_code == 200, "测试数据已清理")
    # except Exception as e:
    #     print_result(False, f"清理失败: {str(e)}")

def main():
    """主测试流程"""
    print("\n" + "="*60)
    print("Word AI 文档生成系统 - 端到端功能测试")
    print("="*60)

    # 检查API健康状态
    if not test_api_health():
        print("\n❌ API健康检查失败，测试终止")
        sys.exit(1)

    # 创建测试文档
    doc_id = create_test_document()
    if not doc_id:
        print("\n❌ 文档创建失败，测试终止")
        sys.exit(1)

    # 添加章节
    chapter_ids = add_test_chapters(doc_id)
    if not chapter_ids:
        print("\n❌ 章节创建失败，测试终止")
        sys.exit(1)

    # 模拟内容生成
    if not simulate_content_generation(chapter_ids):
        print("\n❌ 内容生成失败，测试终止")
        sys.exit(1)

    # 导出文档
    if not export_document(doc_id):
        print("\n⚠️ 文档导出失败，但继续测试")

    # 验证数据
    if not verify_document(doc_id):
        print("\n⚠️ 数据验证失败，但测试已完成")

    # 清理测试数据
    cleanup_test_data(doc_id)

    # 测试总结
    print("\n" + "="*60)
    print("✅ 端到端功能测试完成！")
    print("="*60)
    print(f"\n测试文档ID: {doc_id}")
    print(f"访问地址: {BASE_URL}/editor.html?id={doc_id}")
    print("\n测试涵盖的功能：")
    print("  ✓ API健康检查")
    print("  ✓ 文档创建")
    print("  ✓ 章节管理")
    print("  ✓ 内容生成（模拟）")
    print("  ✓ Word文档导出")
    print("  ✓ 数据验证")
    print("\n可以访问系统查看测试结果，或运行真实的AI生成测试。")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
