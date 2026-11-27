# -*- coding: UTF-8 -*-
"""逻辑推理谜题专家系统 —— 命令行交互入口。

用法: python3 cli.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb import PUZZLES, solve, backward_demo, export_web, EGG_KEYWORD


def main():
    print("🧩 逻辑推理谜题专家系统 CLI v2.1")
    print("用产生式规则解决经典逻辑谜题，展示完整推理链。\n")
    here = os.path.dirname(os.path.abspath(__file__))

    while True:
        print("=" * 60)
        for n, (name, builder, filename) in PUZZLES.items():
            kb = builder()
            print(f"  {n}. {name}  ({len(kb)} 条规则)")
        print("  4. 重新导出 kb.json / kb2.json / kb3.json")
        print("  0. 退出")
        print("=" * 60)
        choice = input("\n选择 [0-4]: ").strip()
        if choice == "0":
            break
        if choice == "4":
            for n, (name, builder, filename) in PUZZLES.items():
                export_web(builder(), os.path.join(here, filename))
                print("已导出", filename)
            continue
        if choice not in ("1", "2", "3"):
            print("无效选择")
            continue

        n = int(choice)
        name, builder, _ = PUZZLES[n]
        kb = builder()
        print(f"\n【{name}】线索：")
        if n == 1:
            print("  · A 说：『我们俩都是骗子。』")
            print("  · 身份只有骑士（永远说真话）与骗子（永远说假话）两种")
        elif n == 2:
            print("  1. 甲住最左边(1号)   4. 丙住最右边(3号)")
            print("  2. 乙住红房子         5. 养猫的人住乙隔壁")
            print("  3. 养鱼的人住绿房     6. 1号不是绿房子")
        else:
            print("  1. 挪威人住最左边     4. 挪威人喝茶")
            print("  2. 英国人喝牛奶       5. 养斑马的人住英国人隔壁")
            print("  3. 德国人养狗")

        egg = input(f"\n输入彩蛋关键词（直接回车跳过，提示：{EGG_KEYWORD}）: ").strip()
        solve(n, egg=egg or None)

        b = input("\n是否演示反向链证明树？[y/N]: ").strip().lower()
        if b == "y":
            goal = input("目标结论（默认 解答）: ").strip() or "解答"
            backward_demo(n, goal)


if __name__ == "__main__":
    main()
