# -*- coding: UTF-8 -*-
"""
逻辑推理谜题专家系统 —— 三套知识库
=====================================
用产生式规则解决经典逻辑谜题，展示严谨的正向链 / 反向链推导过程。

  KB1  骑士与骗子：A 说「我们俩都是骗子」，推出 A=骗子、B=骑士
  KB2  谁养鱼（三户简化版）：甲/乙/丙、颜色、宠物三方约束
  KB3  迷你斑马谜题：国籍、饮料、宠物三类属性交叉约束

每套知识库 21 条规则（20 条推理/验证规则 + 1 条隐藏彩蛋规则），合计 63 条。
推理内核复用 ../expert-system/engine/core.py。
"""

import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "expert-system", "engine"))
from core import KnowledgeBase, Rule, Condition, Action, Operator, Fact, InferenceEngine

EGG_KEYWORD = "solcat悖论"
EGG_TEXT = ("🌀 SOLCAT 悖论协议已解锁：『这句话是假的。』"
            "——如果它为真，则它为假；如果它为假，则它为真。推理在此自指处停步，恭喜你抵达逻辑的边界。")

C = KnowledgeBase.condition
A = KnowledgeBase.action


def _egg_rule():
    return Rule(
        "META-EGG", "SOLCAT 悖论协议",
        [C("彩蛋输入", Operator.CONTAINS, EGG_KEYWORD)],
        [A("彩蛋结论", EGG_TEXT, 1.0, "assert"),
         A("建议", "彩蛋已解锁：在控制台输入 SOLCAT-ES-2K26 查看完整署名。", 1.0, "recommend")],
        cf=0.99, priority=99, description="隐藏规则：输入「solcat悖论」解锁自指悖论",
        tags={"彩蛋", "隐藏"}
    )


def _base(name, desc):
    kb = KnowledgeBase(name, desc)
    kb.version = "2.1"
    kb.author = "SOLCAT Expert Systems Lab"
    kb.meta = {"domain": "逻辑谜题", "egg": EGG_KEYWORD, "reasoning": "正向链 + 反向链"}
    return kb


def build_knights_kb() -> KnowledgeBase:
    """谜题一：骑士与骗子。"""
    kb = _base("骑士与骗子", "A 说：我们俩都是骗子。用反证法与排除法确定两人身份")
    T = Operator.TRUE

    def r(i, n, conds, key, val, cf, p, d):
        kb.add(Rule(i, n, conds, [A(key, val, 1.0, "assert")], cf=cf, priority=p,
                    description=d, tags={"推理", "骑士骗子"}))

    # 已知线索作为规则前提：线索_A陈述 = "两人都骗子"
    r("KN-01", "反证起点", [C("线索_A陈述", Operator.EQ, "两人都骗子")],
      "矛盾_A骑士", True, 0.99, 9, "假设A是骑士⇒A说真话⇒两人都是骗子⇒A是骗子，与假设矛盾")
    r("KN-02", "淘汰A骑士分支", [C("矛盾_A骑士", T, True), C("候选_A骑士", T, True)],
      "排除_A骑士", True, 0.97, 8, "反证法：A不可能是骑士")
    r("KN-03", "确定A身份", [C("排除_A骑士", T, True), C("候选_A骗子", T, True)],
      "A身份", "骗子", 0.98, 8, "身份只有两种，排除骑士后A必为骗子")
    r("KN-04", "A的陈述为假", [C("A身份", Operator.EQ, "骗子"), C("线索_A陈述", Operator.EQ, "两人都骗子")],
      "A陈述为假", True, 0.99, 7, "骗子必说谎，故『两人都骗子』为假")
    r("KN-05", "推出B身份", [C("A陈述为假", T, True), C("A身份", Operator.EQ, "骗子")],
      "B身份", "骑士", 0.97, 8, "『两人都骗子』为假且A确为骗子 ⇒ B不是骗子 ⇒ B是骑士")
    r("KN-06", "排除B骗子", [C("候选_B骗子", T, True), C("B身份", Operator.EQ, "骑士")],
      "排除_B骗子", True, 0.96, 6, "B已确定为骑士，骗子分支淘汰")
    r("KN-07", "交叉复核B身份", [C("排除_B骗子", T, True), C("候选_B骑士", T, True)],
      "B身份复核", "骑士", 0.93, 6, "从候选集合再次确认B为骑士")
    r("KN-08", "合成解答", [C("A身份", Operator.EQ, "骗子"), C("B身份", Operator.EQ, "骑士")],
      "解答", "A是骗子，B是骑士", 0.99, 12, "汇合两条身份结论")
    r("KN-09", "唯一性验证", [C("解答", Operator.CONTAINS, "A是骗子"), C("排除_A骑士", T, True), C("排除_B骗子", T, True)],
      "唯一解确认", True, 0.97, 10, "四种身份组合中仅此一种不产生矛盾")
    r("KN-10", "说真话者", [C("A身份", Operator.EQ, "骗子"), C("B身份", Operator.EQ, "骑士")],
      "说真话者", "B", 0.94, 5, "骑士说真话")
    r("KN-11", "说谎者", [C("A身份", Operator.EQ, "骗子")],
      "说谎者", "A", 0.95, 5, "骗子说谎")
    r("KN-12", "反证法留痕", [C("矛盾_A骑士", T, True), C("排除_A骑士", T, True)],
      "反证法完成", True, 0.96, 4, "记录反证推理路径")
    r("KN-13", "否定双骗子假设", [C("A身份", Operator.EQ, "骗子"), C("B身份", Operator.EQ, "骑士")],
      "双骗子假设", "不成立", 0.98, 7, "若两人都是骗子，则A的陈述为真，与骗子身份矛盾")
    r("KN-14", "否定双骑士假设", [C("A身份", Operator.EQ, "骗子"), C("线索_A陈述", Operator.EQ, "两人都骗子")],
      "双骑士假设", "不成立", 0.96, 6, "若两人都是骑士，则陈述为真⇒两人都是骗子，矛盾")
    r("KN-15", "推理收束", [C("唯一解确认", T, True), C("反证法完成", T, True)],
      "推理完成", True, 0.99, 11, "正向链与反证法均已闭环")
    r("KN-16", "一致性检验", [C("推理完成", T, True), C("解答", Operator.CONTAINS, "A是骗子")],
      "一致性检验", "通过", 0.98, 9, "结论与所有线索一致")
    r("KN-17", "结论等级", [C("一致性检验", Operator.EQ, "通过")],
      "结论等级", "可信", 0.97, 8, "一致性检验通过")
    r("KN-18", "逻辑审计", [C("结论等级", Operator.EQ, "可信"), C("唯一解确认", T, True)],
      "审计通过", True, 0.95, 7, "审计规则：唯一性与一致性均满足")
    r("KN-19", "答案摘要", [C("审计通过", T, True), C("推理完成", T, True)],
      "答案摘要", "骑士与骗子谜题已解：A说谎、B诚实。", 0.96, 6, "生成自然语言摘要")
    r("KN-20", "知识库自检", [C("答案摘要", Operator.CONTAINS, "A说谎"), C("一致性检验", Operator.EQ, "通过")],
      "知识库自检", "通过", 0.94, 5, "规则库自洽性检查")
    kb.add(_egg_rule())
    return kb


def build_fish_kb() -> KnowledgeBase:
    """谜题二：谁养鱼（三户简化版）。"""
    kb = _base("谁养鱼", "甲乙丙三户，由位置/颜色/宠物线索推出唯一解")
    T = Operator.TRUE

    def r(i, n, conds, key, val, cf, p, d):
        kb.add(Rule(i, n, conds, [A(key, val, 1.0, "assert")], cf=cf, priority=p,
                    description=d, tags={"推理", "谁养鱼"}))

    r("RS-01", "甲住最左", [C("线索_甲最左", T, True)], "位置_甲", 1, 0.99, 10, "线索1：甲住1号")
    r("RS-02", "丙住最右", [C("线索_丙最右", T, True)], "位置_丙", 3, 0.99, 10, "线索4：丙住3号")
    r("RS-03", "乙的位置", [C("位置_甲", Operator.EQ, 1), C("位置_丙", Operator.EQ, 3)],
      "位置_乙", 2, 0.98, 9, "排除法：甲1、丙3 ⇒ 乙2")
    r("RS-04", "2号房颜色", [C("位置_乙", Operator.EQ, 2), C("线索_乙红房", T, True)],
      "颜色_2", "红", 0.99, 9, "乙住红房，乙在2号")
    r("RS-05", "排除绿在1号", [C("颜色_2", Operator.EQ, "红"), C("候选_绿1", T, True), C("线索_1号非绿", T, True)],
      "排除_绿1", True, 0.98, 8, "线索6：1号不是绿房")
    r("RS-06", "绿房在3号", [C("颜色_2", Operator.EQ, "红"), C("候选_绿3", T, True), C("排除_绿1", T, True)],
      "颜色_3", "绿", 0.97, 8, "绿色只能在1或3（2号红），1号排除 ⇒ 3号绿")
    r("RS-07", "3号养鱼", [C("颜色_3", Operator.EQ, "绿"), C("线索_养鱼住绿房", T, True)],
      "宠物_3", "鱼", 0.98, 8, "线索3：养鱼的人住绿房")
    r("RS-08", "养鱼人是丙", [C("宠物_3", Operator.EQ, "鱼"), C("位置_丙", Operator.EQ, 3)],
      "养鱼人", "丙", 0.99, 9, "3号住的是丙")
    r("RS-09", "1号养猫", [C("位置_乙", Operator.EQ, 2), C("线索_养猫邻乙", T, True), C("宠物_3", Operator.EQ, "鱼")],
      "宠物_1", "猫", 0.96, 7, "线索5：养猫者住乙隔壁(1或3)；3号养鱼 ⇒ 1号养猫")
    r("RS-10", "甲养猫", [C("宠物_1", Operator.EQ, "猫"), C("位置_甲", Operator.EQ, 1)],
      "甲宠物", "猫", 0.97, 7, "1号是甲")
    r("RS-11", "2号养狗", [C("宠物_1", Operator.EQ, "猫"), C("宠物_3", Operator.EQ, "鱼")],
      "宠物_2", "狗", 0.95, 6, "剩余宠物分配")
    r("RS-12", "1号是蓝房", [C("颜色_2", Operator.EQ, "红"), C("颜色_3", Operator.EQ, "绿")],
      "颜色_1", "蓝", 0.97, 6, "剩余颜色分配")
    r("RS-13", "甲的房子", [C("颜色_1", Operator.EQ, "蓝"), C("位置_甲", Operator.EQ, 1)],
      "甲房子", "蓝", 0.96, 5, "1号是蓝房")
    r("RS-14", "乙养狗", [C("宠物_2", Operator.EQ, "狗"), C("位置_乙", Operator.EQ, 2)],
      "乙宠物", "狗", 0.96, 5, "2号是乙")
    r("RS-15", "丙的房子", [C("养鱼人", Operator.EQ, "丙"), C("颜色_3", Operator.EQ, "绿")],
      "丙房子", "绿", 0.96, 5, "养鱼人住绿房")
    r("RS-16", "合成解答", [C("甲宠物", Operator.EQ, "猫"), C("乙宠物", Operator.EQ, "狗"), C("养鱼人", Operator.EQ, "丙")],
      "解答", "甲住1号蓝房养猫，乙住2号红房养狗，丙住3号绿房养鱼", 0.99, 12, "汇合三方属性")
    r("RS-17", "唯一性验证", [C("解答", Operator.CONTAINS, "丙住3号绿房"), C("排除_绿1", T, True)],
      "唯一解确认", True, 0.97, 10, "绿房位置唯一，解唯一")
    r("RS-18", "全属性一致", [C("唯一解确认", T, True), C("颜色_1", Operator.EQ, "蓝")],
      "全属性一致", "是", 0.96, 9, "颜色/宠物/人物三方属性互不冲突")
    r("RS-19", "答案摘要", [C("全属性一致", Operator.EQ, "是"), C("养鱼人", Operator.EQ, "丙")],
      "答案摘要", "谁养鱼？——丙。", 0.98, 8, "生成自然语言答案")
    r("RS-20", "推理完成", [C("答案摘要", Operator.CONTAINS, "丙"), C("唯一解确认", T, True)],
      "推理完成", True, 0.97, 7, "正向链闭环")
    kb.add(_egg_rule())
    return kb


def build_zebra_kb() -> KnowledgeBase:
    """谜题三：迷你斑马谜题。"""
    kb = _base("迷你斑马谜题", "三国籍三饮料三宠物，通过矛盾消解推出唯一解")
    T = Operator.TRUE

    def r(i, n, conds, key, val, cf, p, d):
        kb.add(Rule(i, n, conds, [A(key, val, 1.0, "assert")], cf=cf, priority=p,
                    description=d, tags={"推理", "斑马"}))

    r("MZ-01", "挪威人住1号", [C("线索_挪威最左", T, True)], "国籍_1", "挪威", 0.99, 10, "线索1")
    r("MZ-02", "挪威人喝茶", [C("国籍_1", Operator.EQ, "挪威"), C("线索_挪威喝茶", T, True)],
      "饮料_1", "茶", 0.99, 9, "线索4")
    r("MZ-03", "假设英住3号生矛盾",
      [C("候选_英3", T, True), C("线索_英喝牛奶", T, True), C("线索_德养狗", T, True), C("线索_斑马邻英", T, True)],
      "假设_英3矛盾", True, 0.97, 9, "若英住3号⇒德住2号养狗；斑马须邻英(2号)，与狗冲突")
    r("MZ-04", "排除英住3号", [C("假设_英3矛盾", T, True), C("候选_英3", T, True)],
      "排除_英3", True, 0.98, 8, "矛盾消解：英国人不可能住3号")
    r("MZ-05", "英国人住2号", [C("排除_英3", T, True), C("国籍_1", Operator.EQ, "挪威"), C("候选_英2", T, True)],
      "国籍_2", "英", 0.97, 8, "1号挪威，英不在3号 ⇒ 英在2号")
    r("MZ-06", "英国人喝牛奶", [C("国籍_2", Operator.EQ, "英"), C("线索_英喝牛奶", T, True)],
      "饮料_2", "牛奶", 0.98, 8, "线索2")
    r("MZ-07", "德国人住3号", [C("国籍_1", Operator.EQ, "挪威"), C("国籍_2", Operator.EQ, "英")],
      "国籍_3", "德", 0.98, 7, "剩余国籍分配")
    r("MZ-08", "德国人养狗", [C("国籍_3", Operator.EQ, "德"), C("线索_德养狗", T, True)],
      "宠物_3", "狗", 0.98, 7, "线索3")
    r("MZ-09", "3号喝咖啡", [C("饮料_1", Operator.EQ, "茶"), C("饮料_2", Operator.EQ, "牛奶")],
      "饮料_3", "咖啡", 0.97, 6, "剩余饮料分配")
    r("MZ-10", "1号养斑马", [C("线索_斑马邻英", T, True), C("国籍_2", Operator.EQ, "英"), C("宠物_3", Operator.EQ, "狗"), C("候选_斑马1", T, True)],
      "宠物_1", "斑马", 0.96, 7, "线索5：斑马邻英(1或3)；3号养狗 ⇒ 1号斑马")
    r("MZ-11", "2号养猫", [C("宠物_1", Operator.EQ, "斑马"), C("宠物_3", Operator.EQ, "狗")],
      "宠物_2", "猫", 0.95, 6, "剩余宠物分配")
    r("MZ-12", "挪威人养斑马", [C("国籍_1", Operator.EQ, "挪威"), C("宠物_1", Operator.EQ, "斑马")],
      "挪威人宠物", "斑马", 0.97, 5, "属性绑定")
    r("MZ-13", "英国人喝牛奶", [C("国籍_2", Operator.EQ, "英"), C("饮料_2", Operator.EQ, "牛奶")],
      "英国人饮料", "牛奶", 0.97, 5, "属性绑定")
    r("MZ-14", "德国人养狗", [C("国籍_3", Operator.EQ, "德"), C("宠物_3", Operator.EQ, "狗")],
      "德国人宠物", "狗", 0.97, 5, "属性绑定")
    r("MZ-15", "合成解答", [C("挪威人宠物", Operator.EQ, "斑马"), C("英国人饮料", Operator.EQ, "牛奶"), C("德国人宠物", Operator.EQ, "狗")],
      "解答", "1号挪威人喝茶养斑马，2号英国人喝牛奶养猫，3号德国人喝咖啡养狗", 0.99, 12, "汇合三类属性")
    r("MZ-16", "矛盾消解确认", [C("解答", Operator.CONTAINS, "2号英国人"), C("排除_英3", T, True)],
      "矛盾消解确认", True, 0.97, 10, "反证分支已排除")
    r("MZ-17", "饮料唯一", [C("矛盾消解确认", T, True), C("饮料_3", Operator.EQ, "咖啡")],
      "饮料分配唯一", "是", 0.96, 9, "饮料三类各归其位")
    r("MZ-18", "宠物唯一", [C("饮料分配唯一", Operator.EQ, "是"), C("宠物_2", Operator.EQ, "猫")],
      "宠物分配唯一", "是", 0.96, 8, "宠物三类各归其位")
    r("MZ-19", "国籍唯一", [C("宠物分配唯一", Operator.EQ, "是"), C("国籍_3", Operator.EQ, "德")],
      "国籍分配唯一", "是", 0.96, 7, "国籍三类各归其位")
    r("MZ-20", "推理完成", [C("国籍分配唯一", Operator.EQ, "是"), C("矛盾消解确认", T, True)],
      "推理完成", True, 0.97, 6, "正向链闭环")
    kb.add(_egg_rule())
    return kb


PUZZLES = {
    1: ("骑士与骗子", build_knights_kb, "kb.json"),
    2: ("谁养鱼", build_fish_kb, "kb2.json"),
    3: ("迷你斑马谜题", build_zebra_kb, "kb3.json"),
}


def initial_facts(n):
    """返回该谜题的已知线索（作为用户事实）。"""
    if n == 1:
        return [
            Fact("线索_A陈述", "两人都骗子"),
            Fact("候选_A骑士", True), Fact("候选_A骗子", True),
            Fact("候选_B骑士", True), Fact("候选_B骗子", True),
        ]
    if n == 2:
        return [
            Fact("线索_甲最左", True), Fact("线索_丙最右", True),
            Fact("线索_乙红房", True), Fact("线索_养鱼住绿房", True),
            Fact("线索_1号非绿", True), Fact("线索_养猫邻乙", True),
            Fact("候选_绿1", True), Fact("候选_绿3", True),
        ]
    return [
        Fact("线索_挪威最左", True), Fact("线索_挪威喝茶", True),
        Fact("线索_英喝牛奶", True), Fact("线索_德养狗", True),
        Fact("线索_斑马邻英", True),
        Fact("候选_英2", True), Fact("候选_英3", True), Fact("候选_斑马1", True),
    ]


def export_web(kb, path):
    d = kb.to_dict()
    for rule in d["rules"]:
        for a in rule["actions"]:
            a["type"] = a.pop("action_type", "assert")
    d["egg"] = EGG_KEYWORD
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def solve(n, egg=None, verbose=True):
    name, builder, _ = PUZZLES[n]
    kb = builder()
    facts = initial_facts(n)
    if egg:
        facts.append(Fact("彩蛋输入", egg))
    engine = InferenceEngine(kb)
    wm = engine.forward(facts)
    answer = wm.get("解答")
    egg_fact = wm.get("彩蛋结论")
    fired = [s for s in engine.get_explanation().steps if s.kind == "fire"]
    if verbose:
        print("=" * 66)
        print("🧩 逻辑推理谜题专家系统 · " + name)
        print("=" * 66)
        print("【唯一解】")
        print("  " + (answer.value if answer else "未能推出唯一解"))
        if answer:
            print(f"  置信度 {answer.cf:.1%}")
        if egg_fact:
            print("\n🥚 " + egg_fact.value)
        print(f"\n【推理轨迹】触发 {len(fired)} 条规则")
        for line in engine.get_explanation().timeline():
            print("  " + line)
    return {
        "puzzle": name,
        "answer": answer.value if answer else None,
        "cf": round(answer.cf, 3) if answer else 0,
        "egg": egg_fact.value if egg_fact else None,
        "fired_rules": [s.rule_id for s in fired],
        "trace": engine.get_explanation().to_dict(),
        "kb_size": len(kb),
    }


def backward_proof(kb, goal, facts, max_depth=14):
    """值敏感的反向链证明树：目标 ← 规则 ← 子目标，全部由知识库规则驱动。

    内核的 backward 不校验条件取值，此处在应用层做值敏感的依赖追踪，
    仅使用 kb.rules 的结构，不硬编码任何谜题答案。
    """
    wm = {f.key: f for f in facts}
    tree = []

    def prove(key, depth, visited):
        if depth > max_depth or key in visited:
            return False
        if key in wm:
            return True
        branch = visited | {key}
        for rule in kb.rules:
            if not rule.enabled or not any(a.key == key for a in rule.actions):
                continue
            subs, ok = [], True
            for cond in rule.conditions:
                if cond.negate:
                    continue
                if cond.key in wm:
                    subs.append({"key": cond.key, "op": cond.op.value, "value": cond.value,
                                 "status": "已知"})
                else:
                    child = prove(cond.key, depth + 1, branch)
                    if not child:
                        ok = False
                        break
                    subs.append({"key": cond.key, "op": cond.op.value, "value": cond.value,
                                 "status": "规则推出"})
            if ok and subs:
                tree.append({"goal": key, "rule": rule.id, "name": rule.name,
                             "cf": rule.cf, "conditions": subs, "depth": depth})
                wm[key] = Fact(key, True)
                return True
        return False

    return prove(goal, 0, set()), tree


def backward_demo(n, goal="解答"):
    name, builder, _ = PUZZLES[n]
    kb = builder()
    proved, tree = backward_proof(kb, goal, initial_facts(n))
    print("=" * 66)
    print(f"🔍 反向链演示 · {name} · 目标「{goal}」")
    print("=" * 66)
    print(f"结果: {'可证明' if proved else '无法证明'} · 展开 {len(tree)} 条规则依赖")
    for node in tree:
        indent = "  " * (node["depth"] + 1)
        conds = "、".join(f"{s['key']}({s['status']})" for s in node["conditions"])
        print(f"{indent}└─ 目标「{node['goal']}」← 规则[{node['rule']}] {node['name']}")
        print(f"{indent}   需要: {conds}")
    return proved, tree


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    total = 0
    for n in (1, 2, 3):
        name, builder, filename = PUZZLES[n]
        kb = builder()
        export_web(kb, os.path.join(here, filename))
        total += len(kb)
        print(f"已导出 {filename}: {len(kb)} 条规则")
    print("规则总数:", total)
    solve(1)
