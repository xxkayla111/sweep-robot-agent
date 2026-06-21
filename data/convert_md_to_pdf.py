#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""将扫地机器人100问的Markdown文本转换为正式PDF文件"""

import re
from fpdf import FPDF

SOURCE_FILE = r"d:\AI大模型RAG与智能体开发_Agent项目\data\扫地机器人 100 问.pdf"
OUTPUT_FILE = r"d:\AI大模型RAG与智能体开发_Agent项目\data\扫地机器人100问.pdf"
FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"
FONT_BOLD_PATH = r"C:\Windows\Fonts\simhei.ttf"  # SimHei 本身就很粗，兼作粗体

class PDF(FPDF):
    def __init__(self):
        super().__init__('P', 'mm', 'A4')
        self.add_font('C', '', FONT_PATH)
        self.add_font('CB', '', FONT_BOLD_PATH)
        self.set_auto_page_break(True, 22)

    def footer(self):
        self.set_y(-16)
        self.set_font('C', '', 8)
        self.cell(0, 10, f'— {self.page_no()} —', align='C')


def parse_all_qa(content):
    """解析所有问答对，返回列表 [{question, answer}]"""
    lines = content.split('\n')
    if lines and '﻿' in lines[0]:
        lines[0] = lines[0].replace('﻿', '')

    qas = []
    current_q = None
    current_a_lines = []
    current_section = ''

    for line in lines:
        line = line.rstrip()
        if not line.strip():
            continue

        # 标题行
        if line.startswith('# '):
            continue  # 主标题跳过
        if line.startswith('## '):
            current_section = line[3:].strip()
            continue
        if line.startswith('### '):
            current_section = line[4:].strip()
            continue

        # 检测问答: "数字. " 开头
        q_match = re.match(r'^(\d{1,3})\.\s*\**(.+?)\**$', line)
        if q_match:
            # 保存上一个QA
            if current_q:
                qas.append({
                    'number': qas[-1]['number'] + 1 if qas else int(q_match.group(1)),
                    'question': current_q,
                    'answer': '\n'.join(current_a_lines).strip(),
                })

            num = int(q_match.group(1))
            q_text = q_match.group(2).strip().rstrip('?').rstrip('?') + '？'
            current_q = f'{num}. {q_text}'
            current_a_lines = []
            continue

        # 跳过过渡文字
        if '后续61-100问' in line or '此处省略' in line:
            # 检查同一行是否跟了问答
            remainder = re.sub(r'[（(]后续.*?[)）]', '', line)
            remainder = remainder.replace('，此处省略部分重复格式，仅列出核心问题与答案', '')
            if remainder.strip():
                # 尝试匹配问答
                parts = re.split(r'(\d{1,3}\.\s*)', remainder.strip())
                for i, part in enumerate(parts):
                    if re.match(r'^\d{1,3}\.\s*$', part) and i+1 < len(parts):
                        if current_q:
                            qas.append({
                                'number': len(qas) + 1,
                                'question': current_q,
                                'answer': '\n'.join(current_a_lines).strip(),
                            })
                        num_str = part.strip().rstrip('.')
                        # 后面的是问题和答案
                        q_a_text = parts[i+1]
                        # 尝试分离问题和答案
                        dash_pos = q_a_text.find(' - ')
                        if dash_pos > 0:
                            num2 = int(num_str)
                            current_q = f'{num2}. {q_a_text[:dash_pos].strip()}？'
                            current_a_lines = [q_a_text[dash_pos+3:].strip()]
                        else:
                            num2 = int(num_str)
                            current_q = f'{num2}. {q_a_text.strip()}？'
                            current_a_lines = []
            continue

        # 答案行 (以 '- ' 开头)
        if line.startswith('- '):
            current_a_lines.append(line[2:].strip())
            continue

        # 其他行：可能是不带**标记的问答标题（61-100区域）
        q_match2 = re.match(r'^(\d{1,3})\.\s*(.+)', line)
        if q_match2:
            if current_q:
                qas.append({
                    'number': len(qas) + 1,
                    'question': current_q,
                    'answer': '\n'.join(current_a_lines).strip(),
                })
            num2 = int(q_match2.group(1))
            rest = q_match2.group(2).strip()
            # 分离问题和可能跟随的答案
            if ' - ' in rest:
                q_part, a_part = rest.split(' - ', 1)
                current_q = f'{num2}. {q_part.strip().rstrip("?")}？'
                current_a_lines = [a_part.strip()]
            elif rest.endswith('？') or rest.endswith('?'):
                current_q = f'{num2}. {rest.rstrip("?").rstrip("?")}？'
                current_a_lines = []
            else:
                current_q = f'{num2}. {rest}？'
                current_a_lines = []

    # 保存最后一个
    if current_q:
        qas.append({
            'number': len(qas) + 1,
            'question': current_q,
            'answer': '\n'.join(current_a_lines).strip(),
        })

    return qas


def generate_pdf(qas, output_path):
    pdf = PDF()
    pdf.set_left_margin(22)
    pdf.set_right_margin(22)

    # ==== 封面 ====
    pdf.add_page()
    pdf.ln(45)
    pdf.set_font('CB', '', 26)
    pdf.cell(0, 12, '扫地机器人 100 问', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    # 装饰线
    x0 = 55
    y0 = pdf.get_y()
    pdf.set_line_width(0.6)
    pdf.set_draw_color(80, 80, 80)
    pdf.line(x0, y0, 210 - x0, y0)
    pdf.ln(10)
    pdf.set_font('C', '', 11)
    pdf.cell(0, 7, '扫地机器人选购 · 使用 · 维护全攻略', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.cell(0, 7, '导航技术 | 硬件参数 | 选购指南 | 使用维护 | 故障排查 | 进阶功能', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(20)
    pdf.set_font('C', '', 9)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 7, '生成日期：2026年6月15日', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)

    # ==== 正文 ====
    pdf.add_page()

    # 大标题
    pdf.set_font('CB', '', 20)
    pdf.cell(0, 10, '扫地机器人 100 问', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    current_heading = ''
    for qa in qas:
        # 检测章节变化（通过问题编号范围）
        num = qa['number']

        headings = {
            1: '一、基础与技术类 — 导航与路径规划',
            11: '一、基础与技术类 — 核心硬件',
            21: '二、使用与维护类',
            31: '三、选购与对比类',
            41: '四、故障与解决类',
            51: '五、进阶与功能类',
        }
        for start_num, heading in sorted(headings.items(), reverse=True):
            if num == start_num:
                current_heading = heading
                # 写两级标题
                pdf.ln(3)
                pdf.set_font('CB', '', 14)
                pdf.cell(0, 8, heading, align='L', new_x="LMARGIN", new_y="NEXT")
                pdf.ln(4)
                # 细线分隔
                pdf.set_line_width(0.3)
                pdf.set_draw_color(180, 180, 180)
                y = pdf.get_y()
                pdf.line(22, y, 188, y)
                pdf.set_draw_color(0, 0, 0)
                pdf.ln(4)
                break

        # 检查是否需要分页（如果剩余空间不足30mm）
        if pdf.get_y() > 260:
            pdf.add_page()

        # 写问题（加粗）
        pdf.set_font('CB', '', 10)
        q_text = qa['question']
        # 确保以问号结尾
        if not q_text.endswith('？') and not q_text.endswith('?'):
            q_text = q_text.rstrip() + '？'
        pdf.ln(1.5)
        pdf.multi_cell(166, 6, q_text, align='L')

        # 写答案
        pdf.set_font('C', '', 9.5)
        answer = qa['answer']
        if answer:
            pdf.multi_cell(166, 5.5, answer, align='L')
        pdf.ln(1)

    # 输出
    pdf.output(output_path)
    print(f'[OK] PDF generated successfully!')
    print(f'     Output: {output_path}')
    print(f'     QA count: {len(qas)}')
    print(f'     Pages: {pdf.page_no()}')


def main():
    with open(SOURCE_FILE, 'r', encoding='utf-8') as f:
        content = f.read()

    qas = parse_all_qa(content)
    print(f'Parsed {len(qas)} Q&A pairs')

    # Check for empty answers
    empty_answers = [q for q in qas if not q['answer'].strip()]
    if empty_answers:
        print(f'[!] Questions with empty answers:')
        for q in empty_answers:
            print(f'   {q["number"]}. {q["question"][:50]}')

    generate_pdf(qas, OUTPUT_FILE)


if __name__ == '__main__':
    main()
