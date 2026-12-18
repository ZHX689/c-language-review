# -*- coding: utf-8 -*-
"""Build a cleaned C-language review DOCX from the 39-page screenshot document."""
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = Path(__file__).resolve().parents[1] / "docs" / "C语言刷题整理.docx"
NAVY = RGBColor(0x1F, 0x38, 0x64)
BLUE = RGBColor(0x2E, 0x5C, 0x9A)
GRAY = RGBColor(0x6B, 0x72, 0x80)
DARK = RGBColor(0x22, 0x28, 0x33)
BODY_FONT = "微软雅黑"
MONO_FONT = "Consolas"


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for name, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{name}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tcPr.append(mar)


def p(doc, text="", size=10.5, bold=False, color=DARK, before=0, after=4,
      align=WD_ALIGN_PARAGRAPH.LEFT, font=BODY_FONT, line=1.45, indent=0, keep=False):
    par = doc.add_paragraph()
    par.alignment = align
    pf = par.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep
    if indent:
        pf.left_indent = Cm(indent)
    run = par.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font if font == BODY_FONT else BODY_FONT)
    run.font.color.rgb = color
    return par


def add_code(doc, code):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    trPr = table.rows[0]._tr.get_or_add_trPr()
    cantSplit = OxmlElement("w:cantSplit")
    trPr.append(cantSplit)
    cell = table.cell(0, 0)
    shade(cell, "F3F5F8")
    set_cell_margins(cell, 90, 90, 140, 140)
    par = cell.paragraphs[0]
    par.paragraph_format.space_before = Pt(0)
    par.paragraph_format.space_after = Pt(0)
    par.paragraph_format.line_spacing = 1.05
    run = par.add_run(code.strip("\n"))
    run.font.name = MONO_FONT
    run.font.size = Pt(8.5)
    run.font.color.rgb = DARK
    run._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def item(doc, no, typ, kp, page, stem, options=None, answer="", explain="", code="", note=""):
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(10)
    par.paragraph_format.space_after = Pt(2)
    par.paragraph_format.keep_with_next = True
    r = par.add_run(f"第{no}题")
    r.bold = True
    r.font.size = Pt(12)
    r.font.name = BODY_FONT
    r._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    r.font.color.rgb = NAVY
    r2 = par.add_run(f"　{typ}")
    r2.bold = True
    r2.font.size = Pt(10)
    r2.font.name = BODY_FONT
    r2._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    r2.font.color.rgb = BLUE
    p(doc, f"知识点：{kp}　|　原文档：第 {page} 页", 8.5, False, GRAY, 0, 5, keep=True)
    p(doc, stem, 10.5, False, DARK, 0, 5, line=1.55, keep=True)
    if options:
        for opt in options:
            p(doc, opt, 10, False, DARK, 0, 2, indent=0.45, line=1.35, keep=True)
    if code:
        add_code(doc, code)
    p(doc, f"【答案】{answer}", 10.5, True, RGBColor(0xB0, 0x2A, 0x2A), 3, 3, keep=True)
    if explain:
        p(doc, f"【解析】{explain}", 9.8, False, DARK, 0, 8, line=1.55)
    if note:
        p(doc, f"【备注】{note}", 9, False, GRAY, 0, 8, line=1.45)


def section(doc, title, intro=""):
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(18)
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.keep_with_next = True
    r = par.add_run(title)
    r.bold = True
    r.font.size = Pt(17)
    r.font.name = BODY_FONT
    r._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    r.font.color.rgb = NAVY
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "1F3864")
    border.append(bottom)
    par._p.get_or_add_pPr().append(border)
    if intro:
        p(doc, intro, 9.5, False, GRAY, 4, 10, line=1.5)


def add_page_number(par):
    run = par.add_run()
    fldChar1 = OxmlElement("w:fldChar"); fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText"); instrText.set(qn("xml:space"), "preserve"); instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar"); fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2)
    run.font.size = Pt(9); run.font.name = BODY_FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    run.font.color.rgb = GRAY


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)

    style = doc.styles["Normal"]
    style.font.name = BODY_FONT
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

    # footer
    footer_p = sec.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = footer_p.add_run("C 语言刷题整理　·　第 ")
    fr.font.size = Pt(9); fr.font.name = BODY_FONT
    fr._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    fr.font.color.rgb = GRAY
    add_page_number(footer_p)
    fr2 = footer_p.add_run(" 页")
    fr2.font.size = Pt(9); fr2.font.name = BODY_FONT
    fr2._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    fr2.font.color.rgb = GRAY

    # cover
    p(doc, "C LANGUAGE · REVIEW NOTES", 9, True, RGBColor(0xB0, 0x8A, 0x3E), 50, 6, WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "C 语言刷题整理", 28, True, NAVY, 0, 8, WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "选择题 · 判断题 · 程序填空 · 程序阅读 · 程序设计", 12, False, BLUE, 0, 20, WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "整理自 39 页练习截图", 10, False, GRAY, 0, 4, WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "按知识点与题型重新编排，合并重复答案页，保留关键代码与解析", 9.5, False, GRAY, 0, 4, WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "2026 年 12 月", 9.5, False, GRAY, 0, 0, WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    # intro
    p(doc, "编写说明", 18, True, NAVY, 0, 8)
    p(doc, "这份文档整理自一份 39 页的 C 语言练习截图。原文档题目顺序较乱，选择题、判断题、程序填空题、程序阅读题、程序设计题和 AI 知识点卡片混在一起，且部分页面只保留了答案或代码。", 10.2, False, DARK, 0, 6, line=1.6)
    p(doc, "整理时按“先题型、后知识点”重排，每题保留原题号、题型、知识点和原文档页码；同一道题的题干、选项、答案、解析和代码尽量放在一起。原文档中重复的答案页、纯代码页不再单独列出，而是合并到对应题目下。", 10.2, False, DARK, 0, 6, line=1.6)
    p(doc, "程序题以“关键代码 + 填空答案 + 思路”为主，不追求逐字复刻原截图的排版；代码中的中文注释保留原意。答案以原文档给出的“正确答案”为准，个别题目补充了必要的解释。", 10.2, False, DARK, 0, 6, line=1.6)
    p(doc, "建议用法：先按章节复习知识点，再遮住答案重做一遍；程序填空题重点看“为什么填这一行”，不要只背答案。", 10.2, False, DARK, 0, 10, line=1.6)

    p(doc, "目录", 14, True, NAVY, 8, 6)
    toc = [
        ("一、选择题与判断题", "C 基础、数据类型、运算符、函数、数组"),
        ("二、程序填空题", "输入输出、分支、循环、函数、数组、字符串"),
        ("三、程序阅读题", "分支、循环、函数静态变量"),
        ("四、程序设计题", "分支、循环、函数、数组、字符串"),
        ("五、知识点卡片", "printf/scanf、优先级、VLA、ASCII、补码"),
    ]
    for name, desc in toc:
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(3)
        r = par.add_run(name); r.bold = True; r.font.size = Pt(10.5); r.font.name = BODY_FONT
        r._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT); r.font.color.rgb = NAVY
        r2 = par.add_run(f"　{desc}"); r2.font.size = Pt(9); r2.font.name = BODY_FONT
        r2._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT); r2.font.color.rgb = GRAY

    doc.add_page_break()

    # ---------------- section 1 ----------------
    section(doc, "一、选择题与判断题", "这一组以概念辨析为主，重点区分“编译/连接/执行”“语法/逻辑错误”“语句/分号”等容易混淆的说法。")
    item(doc, "7", "单项选择题", "C 基础知识", 1,
         "执行 C 程序需要经过编译、连接、执行三个阶段。发现函数名有错误的是哪个阶段？",
         ["A. 编译阶段", "B. 连接阶段", "C. 执行阶段", "D. 编辑阶段"], "B",
         "编译阶段主要检查语法和声明；函数名拼写错误、函数未定义等问题通常在连接阶段由链接器发现。")
    item(doc, "16", "单项选择题", "C 基础知识", 5,
         "C 程序执行要经过编译、连接、执行三个阶段。发现程序有语法错误的是哪个阶段？",
         ["A. 编译阶段", "B. 连接阶段", "C. 执行阶段", "D. 编辑阶段"], "A",
         "语法错误由编译器在编译阶段报告，例如少分号、括号不匹配、关键字拼写错误。")
    item(doc, "43", "判断题", "C 基础知识", 1,
         "在 C 程序中，语句之间必须用分号“;”分隔。", ["A. 对", "B. 错"], "对",
         "C 语句以分号结束，分号也是语句之间的分隔符；复合语句的花括号后面通常不再加分号。")
    item(doc, "62", "判断题", "C 基础知识", 3,
         "分号是 C 语句之间的分隔符，不是语句的一部分。", ["A. 对", "B. 错"], "错",
         "分号是 C 语句的组成部分，不是可有可无的分隔符。例如 `x=1;` 的分号属于这条语句。")
    item(doc, "33", "判断题", "运算符与表达式", 18,
         "在 C 程序中，赋值运算符的优先级最低。", ["A. 对", "B. 错"], "错",
         "赋值运算符优先级很低，但不是最低；逗号运算符的优先级比赋值更低。")
    item(doc, "34", "多项选择题", "数据类型", 2,
         "以下选项中不是 C 语言合法整数的是（ ）。",
         ["A. 10110", "B. 0386", "C. 0Xffa", "D. x2a2"], "BD",
         "B 以 0 开头表示八进制，但 0386 中出现数字 8，非法；D 以字母 x 开头，不是整数常量。A 是十进制，C 是十六进制。")
    item(doc, "49", "判断题", "数据类型", 2,
         "在 C 程序中，无论是整数还是实数，都能准确无误地表示。", ["A. 对", "B. 错"], "错",
         "float/double 用有限位表示实数，很多十进制小数无法精确表示；整数也有范围限制。")
    item(doc, "51", "判断题", "函数基本概念", 3,
         "一个 #include 命令只能指定一个被包含文件。", ["A. 对", "B. 错"], "对",
         "一条 `#include` 指令后面只跟一个文件名；需要包含多个文件时，要写多条 `#include`。")
    item(doc, "61", "判断题", "函数基本概念", 3,
         "花括号“{”和“}”只能作为函数体的定界符。", ["A. 对", "B. 错"], "错",
         "花括号还可以构成复合语句、初始化列表、结构体/数组定义等，不是函数体专用。")
    item(doc, "14", "单项选择题", "格式化输入", 16,
         "对于 `scanf(\"%d%*d%d\", &a, &b);`，输入 `1 2 3`，则变量 b 的值是（ ）。",
         ["A. 2", "B. 1", "C. 3", "D. 不确定"], "C",
         "`%*d` 表示读入一个整数并丢弃，不赋给变量。因此 a 读 1，中间的 2 被跳过，b 读 3。")
    item(doc, "18", "单项选择题", "if 语句", 17,
         "以下不正确的 if 语句形式是（ ）。",
         ["A. `if (x > y && x != y);`", "B. `if (x == y) x += y;`",
          "C. `if (x != y); scanf(\"%d\", &x); else scanf(\"%d\", &y);`",
          "D. `if (x < y) { x++; y++; }`"], "C",
         "C 中 `if (x != y);` 的分号已经结束了 if 语句，后面的 `else` 找不到匹配的 if，语法错误。")
    item(doc, "14", "判断题", "一维数组", 30,
         "`int a[10], m=3; scanf(\"%d\", &a[m]);` 是正确的。", ["A. 对", "B. 错"], "对",
         "a[m] 是数组元素，m=3 在合法下标范围内；取地址后交给 scanf 正确。")
    item(doc, "15", "判断题", "一维数组", 30,
         "`int n; scanf(\"%d\", &n); int a[n];` 是不合法的。", ["A. 对", "B. 错"], "错",
         "这是变长数组（VLA）。C99 支持 VLA，C11 将其列为可选特性；在支持 C99 的编译器中合法。")
    item(doc, "4", "单项选择题", "程序阅读", 10,
         "假定所有变量均已正确说明，下列程序段运行后 x 的值是（ ）。",
         ["A. 34", "B. 4", "C. 35", "D. 3"], "B",
         "a=b=c=0，x=35。`if(!a)` 为真，x-- 得 34；`else if(b);` 不执行；`if(c)` 为假，执行 `else x=4`，最终 x=4。",
         "a=b=c=0; x=35;\nif (!a) x--;\nelse if (b);\nif (c) x=3;\nelse x=4;")
    item(doc, "3", "单项选择题", "程序阅读", 9,
         "以下程序的执行结果是（ ）。",
         ["A. d=20", "B. d=15", "C. d=10", "D. d=5"], "A",
         "a=c=0，b=1，d=20。`if(a)` 为假，进入 `else if(!b)`；!b 为 0，条件为假，不再进入内层 if/else，d 保持 20。",
         "#include <stdio.h>\nint main()\n{\n    int a,b,c,d,x;\n    a=c=0; b=1; d=20;\n    if (a) d=d-10;\n    else if (!b)\n        if (!c) x=15;\n        else x=25;\n    printf(\"d=%d\\n\", d);\n    return 0;\n}")

    # ---------------- section 2 ----------------
    doc.add_page_break()
    section(doc, "二、程序填空题", "程序填空重点关注“表达式怎么写”和“循环/分支的边界”。答案按原文档给出，分号是否要写以题目要求为准。")
    item(doc, "14", "程序填空题", "补码与格式输出", 4,
         "有如下程序，程序的运行结果是（ ）。",
         ["A. -1,37777777777,ffffffff", "B. -1,37777777777,FFFFFFFF", "C. 1,17777777777,ffffffff", "D. -1,17777777777,ffffffff"], "A",
         "int 为 32 位时，-1 的补码是 32 个 1。`%d` 输出 -1；`%o` 按无符号八进制输出 37777777777；`%x` 输出 ffffffff。",
         "#include <stdio.h>\nint main()\n{\n    int a=-1;\n    printf(\"%d,%o,%x\", a, a, a);\n    return 0;\n}")
    item(doc, "7", "程序填空题", "输入输出与顺序结构", 6,
         "从键盘输入英里数，将英里转换为公里，请完善程序。提示：1 英里=1.609 公里；输出形式为“X英里=Y公里”，不用定义小数位数。",
         None, "（1）float mile, kilometer　（2）printf(\"%f英里=%f公里\", mile, kilometer)",
         "第一空定义两个 float 变量；第二空按“X英里=Y公里”的格式输出，`%f` 默认输出 6 位小数。题目要求每空末尾不写分号。",
         "float mile, kilometer;\nprintf(\"请输入英里数：\");\nscanf(\"%f\", &mile);\nkilometer = mile * 1.609;\nprintf(\"%f英里=%f公里\", mile, kilometer);")
    item(doc, "9", "程序填空题", "强制类型转换", 7,
         "从键盘输入两个实数，将其整数部分交换后输出。例如 23.45 和 56.78 交换后变为 56.45 和 23.78。",
         None, "（1）x=(int)t2+t1-(int)t1　（2）y=(int)t1+t2-(int)t2",
         "用 `(int)` 取出整数部分，再用原数减去整数部分得到小数部分。x 的新值 = y 的整数部分 + x 的小数部分；y 同理。",
         "float x, y, t1, t2;\nscanf(\"%f%f\", &x, &y);\nt1=x; t2=y;\nx=(int)t2 + t1 - (int)t1;\ny=(int)t1 + t2 - (int)t2;\nprintf(\"交换后：x=%.2f,y=%.2f\", x, y);")
    item(doc, "15", "程序填空题", "条件运算符", 11,
         "求 a、b、c 三个变量中的最小值，请完善程序。要求 t1 为两数中较小的数。",
         None, "（1）t1=a<b?a:b　（2）t2=c<t1?c:t1",
         "先用条件运算符求 a、b 的较小值存入 t1，再求 t1、c 的较小值存入 t2。",
         "t1 = a < b ? a : b;\nt2 = c < t1 ? c : t1;\nprintf(\"最小值是：%d\\n\", t2);")
    item(doc, "13", "程序填空题", "循环与数位拆分", 19,
         "计算正整数 num 的各位数字之和。例如输入 252 输出 9，输入 202 输出 4。",
         None, "（1）k += num % 10　（2）num > 0",
         "每次用 `num % 10` 取出个位累加到 k，再 `num /= 10` 去掉个位；循环条件是 num 仍大于 0。",
         "int num, k = 0;\nscanf(\"%d\", &num);\ndo {\n    k += num % 10;\n    num /= 10;\n} while (num > 0);\nprintf(\"%d\\n\", k);")
    item(doc, "14", "程序填空题", "循环与最大公约数", 20,
         "求两个正整数 x 和 y 的最大公约数。程序从较小数开始向下找第一个公约数。",
         None, "break;",
         "找到能同时整除 x、y 的 i 后，输出并立即 break，避免继续循环。",
         "for (i = (x<y?x:y); i >= 1; --i)\n    if (x%i==0 && y%i==0) {\n        printf(\"Maximal Common Divisor is: %d\\n\", i);\n        break;\n    }")
    item(doc, "20", "程序填空题", "循环嵌套", 21,
         "输出九九乘法表，请把程序补充完整。",
         None, "（1）for (j=1; j<=i; j++)　（2）printf(\"\\n\");",
         "外层 i 控制行，内层 j 从 1 到 i 输出 `j*i=积`；每行结束输出换行。",
         "for (i=1; i<=9; i++) {\n    for (j=1; j<=i; j++)\n        printf(\"%d*%d=%-4d\", j, i, i*j);\n    printf(\"\\n\");\n}")
    item(doc, "4", "程序填空题", "循环嵌套与图形输出", 22,
         "完善程序，在屏幕上输出由空格和星号组成的三角形图形。",
         None, "（1）for (j=1; j<=5-i; j++)　（2）printf(\"*\");　（3）printf(\"\\n\");",
         "每行先输出 5-i 个空格，再输出 2*i-1 个星号，最后换行；外层 i 控制行数。",
         "for (i=1; i<=5; i++) {\n    for (j=1; j<=5-i; j++) printf(\" \");\n    for (j=1; j<=2*i-1; j++) printf(\"*\");\n    printf(\"\\n\");\n}")
    item(doc, "7", "程序填空题", "循环与素数判断", 24,
         "求两个正整数 m、n 之间的非素数之和（包含 m 和 n）。例如输入 2 和 20，输出 `Sum is: 132`。",
         None, "（1）sum=0　（2）if (i%j==0) break;",
         "对每个 i 从 2 到 sqrt(i) 试除；如果找到因子就 break，说明 i 不是素数，此时 j<=k，把 i 累加到 sum；若循环正常结束（j>k），说明 i 是素数，跳过。",
         "sum = 0;\nfor (i=m; i<=n; i++) {\n    k = sqrt(i);\n    for (j=2; j<=k; j++)\n        if (i%j==0) break;\n    if (j<=k) sum += i;\n}\nprintf(\"Sum is: %d\\n\", sum);")
    doc.add_page_break()
    item(doc, "6/7/8", "程序填空题", "函数基础", 26,
         "三个函数相关的小填空：① 函数不需要形式参数时，形参表为空或写什么？② 定义函数时缺省类型声明，返回值是什么类型？③ 函数值类型缺省时，隐含类型是什么？",
         None, "① void　② int　③ int",
         "C 语言中，函数没有返回值时用 void；如果省略返回值类型，默认是 int。",
         "void f(void);   /* 无参数、无返回值 */\nint g();        /* 省略返回类型，默认 int */")
    item(doc, "4", "程序填空题", "字符串函数", 35,
         "用 strcat 函数把字符串 2 连接到字符串 1 的后面并输出，请补充完整。",
         None, "strcat(str1, str2);",
         "`strcat(dest, src)` 把 src 追加到 dest 末尾，并返回 dest；dest 必须有足够空间。",
         "char str1[80] = \"This is a \", str2[80] = \"test\";\nstrcat(str1, str2);\nprintf(\"Result is: %s\\n\", str1);")
    item(doc, "3", "程序填空题", "getchar/putchar", 39,
         "从键盘读入一个大写字母，转换成小写字母后用 putchar 输出。改正程序中的错误。",
         None, "（1）c1 = getchar();　（2）c2 = c1 + 32;　（3）putchar(c2);",
         "`getchar()` 返回读入的字符，应写成 `c1=getchar();`；小写字母的 ASCII 码比大写大 32；`putchar` 的参数是字符，不要加 `%c`。",
         "char c1, c2;\nprintf(\"Please input a character\\n\");\nc1 = getchar();\nc2 = c1 + 32;\nputchar(c2);")

    # ---------------- section 3 ----------------
    doc.add_page_break()
    section(doc, "三、程序阅读题", "程序阅读题先找“入口”和“出口”，再跟踪关键变量的变化；有函数时注意 static 局部变量的生命周期。")
    item(doc, "13", "程序阅读题", "函数与静态变量", 27,
         "写出下列程序的输出结果。",
         None, "8,17",
         "func 中 `static int m, i=2;` 的 m、i 在两次调用之间保留。第一次：i += m+1 → i=3，m=3+4+1=8；第二次：i += m+1 → i=12，m=12+4+1=17。所以输出 8,17。",
         "int func(int a, int b)\n{\n    static int m, i=2;\n    i += m + 1;\n    m = i + a + b;\n    return m;\n}")
    item(doc, "3", "程序阅读题", "分支与悬空 else", 9,
         "以下程序的执行结果是（ ）。",
         ["A. d=20", "B. d=15", "C. d=10", "D. d=5"], "A",
         "`if(a)` 为假；`else if(!b)` 中 b=1，!b=0，条件为假，整个 else if 不执行，d 保持 20。",
         "int a=0,b=1,c=0,d=20;\nif (a) d=d-10;\nelse if (!b)\n    if (!c) d=15;\n    else d=25;\nprintf(\"d=%d\\n\", d);")

    # ---------------- section 4 ----------------
    doc.add_page_break()
    section(doc, "四、程序设计题", "这一组是完整的编程题，先看“输入—处理—输出”，再套用分支、循环、函数或数组的固定套路。")
    item(doc, "2", "程序设计题", "switch 分支", 8,
         "输入一个百分制成绩，转换为五级制：90 分以上 A，80 分以上 B，70 分以上 C，60 分以上 D，60 分以下 E。要求先判断 0—100，再用 switch 判断等级。",
         None, "见参考代码",
         "把成绩整除 10，映射到 10/9、8、7、6、default 五个分支；switch 中每个 case 记得 break。",
         "int score; char grade;\nscanf(\"%d\", &score);\nif (score<0 || score>100) { printf(\"成绩超出范围！\"); return 0; }\nswitch (score/10) {\n    case 10: case 9: grade='A'; break;\n    case 8: grade='B'; break;\n    case 7: grade='C'; break;\n    case 6: grade='D'; break;\n    default: grade='E';\n}\nprintf(\"等级：%c\", grade);")
    item(doc, "2", "程序设计题", "顺序结构与数学函数", 15,
         "输入三角形三边 a、b、c，用海伦公式计算面积：s=(a+b+c)/2，area=sqrt(s(s-a)(s-b)(s-c))。变量用 float，输出保留 2 位小数。",
         None, "见参考代码",
         "先判断三边能否构成三角形，再套公式；`sqrt` 需要 `#include <math.h>`。",
         "#include <stdio.h>\n#include <math.h>\nint main() {\n    float a,b,c,s,area;\n    scanf(\"%f%f%f\", &a,&b,&c);\n    if (a+b>c && a+c>b && b+c>a) {\n        s=(a+b+c)/2;\n        area=sqrt(s*(s-a)*(s-b)*(s-c));\n        printf(\"area=%.2f\", area);\n    }\n    return 0;\n}")
    item(doc, "14", "程序设计题", "函数与辗转相除法", 28,
         "用函数和辗转相除法求两个整数的最大公约数。",
         None, "见参考代码",
         "`gcd(x,y)`：当 y≠0 时，反复令 t=x%y，x=y，y=t；循环结束时 x 就是最大公约数。",
         "int gcd(int x, int y) {\n    int t;\n    while (y != 0) {\n        t = x % y;\n        x = y;\n        y = t;\n    }\n    return x;\n}")
    item(doc, "8", "程序设计题", "二维数组与杨辉三角", 34,
         "编写程序输出 10 行杨辉三角形，要求用 `printf(\"%4d\", a[i][j]);` 输出。",
         None, "见参考代码",
         "每行首尾为 1；其余元素 `a[i][j]=a[i-1][j-1]+a[i-1][j]`。",
         "int a[10][10];\nfor (int i=0; i<10; i++) {\n    a[i][0]=a[i][i]=1;\n    for (int j=1; j<i; j++)\n        a[i][j]=a[i-1][j-1]+a[i-1][j];\n}\nfor (int i=0; i<10; i++) {\n    for (int j=0; j<=i; j++) printf(\"%4d\", a[i][j]);\n    printf(\"\\n\");\n}")
    item(doc, "7", "程序设计题", "字符数组与字符串", 36,
         "实现将两个字符串连接起来并输出，要求不使用 strcat 函数。",
         None, "见参考代码",
         "先找到 str1 的结束符 `\\0` 位置，再把 str2 的字符逐个复制到 str1 后面，最后补 `\\0`。",
         "char str1[100], str2[50];\nint i=0, j=0;\ngets(str1); gets(str2);\nwhile (str1[i] != '\\0') i++;\nwhile (str2[j] != '\\0') { str1[i++] = str2[j++]; }\nstr1[i] = '\\0';\nprintf(\"the catenated string is: %s\\n\", str1);")
    item(doc, "6", "程序设计题", "字符数组与查找", 37,
         "在一个字符串中查找指定字符，输出出现次数及每次出现的位置（从 0 开始）；如果不存在，输出提示信息。",
         None, "见参考代码",
         "用 `gets(a)` 读整行，`scanf(\"%c\",&ch)` 读目标字符；遍历数组，相等就把下标存入 b 数组并计数。",
         "char ch, a[50];\nint i, j=0, m, flag=0, b[50];\ngets(a);\nscanf(\"%c\", &ch);\nfor (i=0; a[i]!='\\0'; i++)\n    if (a[i]==ch) { b[j++]=i; flag=1; }\nif (!flag) printf(\"%c not in string\", ch);\nelse {\n    printf(\"Have %d %c in string\\n\", j, ch);\n    printf(\"position is:\");\n    for (m=0; m<j; m++) printf(\"%d \", b[m]);\n}")

    # ---------------- section 5 ----------------
    doc.add_page_break()
    section(doc, "五、知识点卡片", "原文档中夹带的几张 AI 总结卡片，单独整理为速查卡。")
    p(doc, "1. printf / scanf 与 double", 12, True, BLUE, 8, 3)
    p(doc, "输出 double 用 `%f`；输入 double 必须用 `%lf`。float 输出和输入都用 `%f`。记忆：输出用 %f，输入用 %lf；printf 的 l 可省，scanf 的 l 不能省。", 10, False, DARK, 0, 6, line=1.55)
    add_code(doc, "printf(\"%f\", d);\nscanf(\"%lf\", &d);\nfloat f; printf(\"%f\", f); scanf(\"%f\", &f);")
    p(doc, "2. 运算符优先级（从高到低）", 12, True, BLUE, 8, 3)
    p(doc, "括号、下标、成员、后置 ++ → 单目 → 算术（* / %，+ -）→ 移位 → 关系 → 位运算 → 逻辑 → 条件 ?: → 赋值 → 逗号。赋值不是最低，逗号才是最低。", 10, False, DARK, 0, 6, line=1.55)
    p(doc, "3. 变长数组 VLA", 12, True, BLUE, 8, 3)
    p(doc, "`int n; scanf(\"%d\",&n); int a[n];` 在 C99 中合法；C11 把 VLA 列为可选特性，是否支持取决于编译器。C++ 标准不支持 VLA。", 10, False, DARK, 0, 6, line=1.55)
    p(doc, "4. ASCII 速查", 12, True, BLUE, 8, 3)
    p(doc, "`'0'`=48，`'A'`=65，`'a'`=97；小写字母 = 对应大写字母 + 32；数字字符 = 数值 + 48。", 10, False, DARK, 0, 6, line=1.55)
    p(doc, "5. 补码与无符号输出", 12, True, BLUE, 8, 3)
    p(doc, "32 位 int 的 -1 补码是 32 个 1：`%d` 输出 -1，`%o` 输出 37777777777，`%x` 输出 ffffffff。", 10, False, DARK, 0, 6, line=1.55)

    # appendix
    p(doc, "附录：原文档页码索引", 14, True, NAVY, 14, 5)
    rows = [
        ("第 1 页", "第 7 题、第 43 题"),
        ("第 2 页", "第 34 题、第 49 题"),
        ("第 3 页", "第 51、61、62 题"),
        ("第 4 页", "printf/scanf 卡片、第 14 题（补码）"),
        ("第 5 页", "第 16 题"),
        ("第 6 页", "第 7 题（英里转公里）"),
        ("第 7 页", "第 9 题（交换整数部分）"),
        ("第 8 页", "switch 成绩转换程序"),
        ("第 9 页", "程序阅读（d=20）"),
        ("第 10 页", "第 4 题（x=4）"),
        ("第 11 页", "第 15 题（三数最小值）"),
        ("第 12–13 页", "第 17 题（三位数拆分）"),
        ("第 14 页", "个税计算程序"),
        ("第 15 页", "三角形面积程序"),
        ("第 16 页", "第 14 题（%*d）"),
        ("第 17 页", "第 18 题（if 形式）"),
        ("第 18 页", "优先级卡片、第 33 题"),
        ("第 19 页", "第 13 题（各位数字和）"),
        ("第 20 页", "第 14 题（最大公约数）"),
        ("第 21 页", "第 20 题（九九表）"),
        ("第 22–23 页", "第 4 题（图形填空）"),
        ("第 24–25 页", "第 7 题（非素数之和）"),
        ("第 26 页", "第 6/7/8 题（函数基础）"),
        ("第 27 页", "第 13 题（静态变量）"),
        ("第 28–29 页", "辗转相除法程序"),
        ("第 30 页", "第 14/15 题（数组判断）、VLA 卡片"),
        ("第 31 页", "二维数组代码"),
        ("第 32–33 页", "矩阵填空"),
        ("第 34–35 页", "杨辉三角、第 8 题、strcat"),
        ("第 36 页", "字符串连接程序"),
        ("第 37–38 页", "字符查找程序"),
        ("第 39 页", "第 3 题（getchar/putchar）"),
    ]
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    trPr = table.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    hdr = table.rows[0].cells
    for i, text in enumerate(("原文档页", "对应内容")):
        hdr[i].text = ""
        shade(hdr[i], "1F3864")
        par = hdr[i].paragraphs[0]
        r = par.add_run(text); r.bold = True; r.font.size = Pt(9); r.font.name = BODY_FONT
        r._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT); r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for page, content in rows:
        cells = table.add_row().cells
        for i, text in enumerate((page, content)):
            cells[i].text = ""
            par = cells[i].paragraphs[0]
            r = par.add_run(text); r.font.size = Pt(9); r.font.name = BODY_FONT
            r._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT); r.font.color.rgb = DARK
    for row in table.rows:
        row.cells[0].width = Cm(3.0)
        row.cells[1].width = Cm(13.0)

    p(doc, "说明：原文档中还有少量纯答案页、纯代码页和重复截图，已合并到对应题目，不再单独列出。", 8.5, False, GRAY, 10, 0, line=1.45)

    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()
