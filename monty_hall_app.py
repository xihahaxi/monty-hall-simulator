import streamlit as st
import numpy as np
import random
import matplotlib.pyplot as plt


# =================================================================
# 核心三门问题逻辑函数 (单次游戏)
# =================================================================

def run_single_game(initial_choice, switch_strategy):
    """
    运行一次三门问题游戏。
    """

    doors = [1, 2, 3]
    car_door = random.choice(doors)

    # 1. 主持人开门 (必须是山羊且不是玩家的初始选择)

    doors_to_open = [d for d in doors if d != car_door and d != initial_choice]

    if len(doors_to_open) == 2:
        opened_door = random.choice(doors_to_open)
    else:  # len(doors_to_open) == 1
        opened_door = doors_to_open[0]

    # 2. 玩家做出最终选择（切换或坚持）

    if switch_strategy:
        # 切换策略：选择剩下未开的那扇门
        remaining_doors = [d for d in doors if d != initial_choice and d != opened_door]
        final_choice = remaining_doors[0] if remaining_doors else initial_choice
    else:
        # 坚持策略：保持初始选择
        final_choice = initial_choice

    # 3. 判断结果
    won = (final_choice == car_door)

    return won, car_door, opened_door, final_choice


# =================================================================
# 大规模模拟函数 (未使用缓存的迭代器版本，用于动态绘图)
# =================================================================

def simulation_iterator(num_trials):
    """
    生成器：迭代运行模拟，每次返回当前的累积获胜频率。
    """
    stay_win_count = 0
    switch_win_count = 0
    doors = [1, 2, 3]

    for i in range(1, num_trials + 1):
        car_door = random.choice(doors)
        initial_choice = 1

        # --- 策略 A: 坚持不换 ---
        if initial_choice == car_door:
            stay_win_count += 1

        # --- 策略 B: 切换 ---
        doors_to_open = [d for d in doors if d != car_door and d != initial_choice]
        if doors_to_open:
            opened_door = random.choice(doors_to_open) if len(doors_to_open) == 2 else doors_to_open[0]
        else:
            opened_door = -1

        remaining_doors = [d for d in doors if d != initial_choice and d != opened_door]

        if remaining_doors and remaining_doors[0] == car_door:
            switch_win_count += 1

        # 返回当前状态
        yield i, stay_win_count / i, switch_win_count / i


# =================================================================
# Streamlit 应用布局
# =================================================================

st.set_page_config(layout="wide")
st.title("🚪 三门问题 (Monty Hall Problem) 模拟器")

# --- 1. 介绍部分 ---
with st.expander("❓ 三门问题简介", expanded=True):
    st.markdown("""
    三门问题源自美国电视游戏节目《Let's Make a Deal》，其结论违反直觉，是概率论中著名的悖论之一。
    * 您面对 **3** 扇关闭的门。其中 **1** 扇门后是**汽车 (大奖)**，另外 **2** 扇门后是**山羊 (安慰奖)**。
    * **步骤 1：** 您选择一扇门 (例如 1 号门)。您的获奖概率是 **1/3**。
    * **步骤 2：** 主持人必须打开一扇**您未选且门后是山羊**的门。
    * **步骤 3：** 主持人问您：是否要**切换**到另一扇未开的门？

    **理论结论：** 切换选择，获奖概率会从 1/3 提高到 **2/3**。
    """)

# =================================================================
# 2. 交互式单次游戏体验
# =================================================================

st.header("1. 交互式单次游戏体验")

# 初始化 Session State
if 'game_stage' not in st.session_state:
    st.session_state.game_stage = 0
    st.session_state.initial_choice = None
    st.session_state.car_door = None
    st.session_state.opened_door = None
    st.session_state.final_choice = None
    st.session_state.result = None
    st.session_state.switched = None

# --- 游戏流程 ---

# 0. 初始选择阶段
if st.session_state.game_stage == 0:
    st.markdown("---")
    st.subheader("请选择一扇门：")

    col1, col2, col3 = st.columns(3)

    if col1.button("🚪 门 1", key="d1"):
        st.session_state.initial_choice = 1
        st.session_state.game_stage = 1
        st.rerun()
    if col2.button("🚪 门 2", key="d2"):
        st.session_state.initial_choice = 2
        st.session_state.game_stage = 1
        st.rerun()
    if col3.button("🚪 门 3", key="d3"):
        st.session_state.initial_choice = 3
        st.session_state.game_stage = 1
        st.rerun()

# 1. 切换选择阶段
if st.session_state.game_stage == 1:

    if st.session_state.car_door is None:
        won, car_door, opened_door, _ = run_single_game(st.session_state.initial_choice, False)
        st.session_state.car_door = car_door
        st.session_state.opened_door = opened_door

    remaining_door = \
        [d for d in [1, 2, 3] if d != st.session_state.initial_choice and d != st.session_state.opened_door][0]

    st.markdown(f"---")
    st.subheader(f"您最初选择了 🚪 **门 {st.session_state.initial_choice}**。")
    st.info(f"主持人打开了 🚪 **门 {st.session_state.opened_door}**，门后是山羊 🐐。")

    st.warning("现在，您要坚持选择，还是切换？")

    col_stay, col_switch = st.columns(2)

    # 坚持策略
    if col_stay.button("🔒 我坚持选择！"):
        switch_strategy = False
        won, _, _, final_choice = run_single_game(st.session_state.initial_choice, switch_strategy)
        st.session_state.final_choice = final_choice
        st.session_state.result = won
        st.session_state.game_stage = 2
        st.session_state.switched = False
        st.rerun()

    # 切换策略
    if col_switch.button(f"💡 我要切换到 🚪 门 {remaining_door}！"):
        switch_strategy = True
        won, _, _, final_choice = run_single_game(st.session_state.initial_choice, switch_strategy)
        st.session_state.final_choice = final_choice
        st.session_state.result = won
        st.session_state.game_stage = 2
        st.session_state.switched = True
        st.rerun()

# 2. 结果揭晓阶段 (增强直觉解释)
if st.session_state.game_stage == 2:
    st.markdown("---")

    # 最终结果信息
    if st.session_state.result:
        st.balloons()
        st.success(f"🎉 恭喜！您最终选择了 🚪 **门 {st.session_state.final_choice}**，门后是 **汽车** 🚗！")
    else:
        st.error(f"😢 很遗憾，您最终选择了 🚪 **门 {st.session_state.final_choice}**，门后是 **山羊** 🐐。")

    st.markdown(f"**🚪 汽车在 门 {st.session_state.car_door} 后。**")

    # **您的决策总结**
    st.markdown("### 📢 您的决策总结与概率原理：")

    initial_choice = st.session_state.initial_choice
    opened_door = st.session_state.opened_door
    remaining_door = [d for d in [1, 2, 3] if d != initial_choice and d != opened_door][0]

    # --- 概率分析 ---
    col_prob_1, col_prob_2 = st.columns(2)
    with col_prob_1:
        st.metric(f"坚持选择的理论获奖概率", "33.33%", delta="1/3")
    with col_prob_2:
        st.metric(f"切换选择的理论获奖概率", "66.67%", delta="2/3")

    st.markdown("---")

    # --- 基于本轮结果的概率教学分析 (直觉解释) ---

    if st.session_state.switched:  # 用户选择了切换

        if st.session_state.result:
            # 切换获胜 (概率 2/3)
            st.success("✅ **本轮分析：您切换了，并获胜！**")
            st.markdown(
                f"**🔑 获胜原理 (直觉解释)：** 获胜是因为您的**初始选择 (门 {initial_choice}) 是错的**，概率是 **2/3**。当您选错时，汽车必然在剩下两扇门中的一扇。主持人排除了一扇山羊门 (门 {opened_door}) 后，**汽车的 $2/3$ 的概率被“转移”或“积累”到了您切换的门 {remaining_door} 上**。所以切换让您赢了！"
            )
        else:
            # 切换失败 (概率 1/3)
            st.error(f"❌ **本轮分析：您切换了，但失败了。**")
            st.markdown(
                f"**🔑 失败原理 (直觉解释)：** 失败是因为您的**初始选择 (门 {initial_choice}) 是对的**，概率是 **1/3**。当您初始选择正确时，主持人开启另一扇山羊门只是在给你干扰。您后来决定切换时，您必然会输掉游戏。"
            )

    else:  # 用户选择了坚持

        if st.session_state.result:
            # 坚持获胜 (概率 1/3)
            st.warning("⚠️ **本轮分析：您坚持了，并获胜！**")
            st.markdown(
                f"**🔑 获胜原理 (直觉解释)：** 获胜是因为您的**初始选择 (门 {initial_choice}) 是对的**，概率是 **1/3**。您坚持选择，最终获胜。如果本轮您切换，您会输！"
            )
            st.info(f"💡 **总结：** 您的获胜是基于 1/3 的小概率事件。从长远来看，**坚持**策略的成功率仅有 1/3。")
        else:
            # 坚持失败 (概率 2/3)
            st.error("❌ **本轮分析：您坚持了，并失败了。**")
            st.markdown(
                f"**🔑 失败原理 (直觉解释)：** 失败是因为您的**初始选择 (门 {initial_choice}) 是错的**，概率是 **2/3**。因此，汽车必然在另一扇未开的门 (**门 {remaining_door}**) 后。如果您选择了切换，您本可以抓住 $2/3$ 的概率获胜！"
            )

    if st.button("再玩一次 (清空状态)"):
        st.session_state.clear()
        st.rerun()

st.markdown("---")

# =================================================================
# 3. 大规模模拟验证 (动态更新)
# =================================================================

st.header("2. 大规模模拟验证 (动态实时绘图)")

col_sim_controls, col_sim_plot = st.columns([1, 2])

with col_sim_controls:
    st.markdown("### 📊 模拟设置")
    # 动态模拟建议上限低一些，避免浏览器卡顿
    num_trials = st.slider(
        "选择模拟次数 N (实时更新上限)",
        min_value=100,
        max_value=5000,
        value=1000,
        step=100,
        key="slider_num_trials_dynamic"
    )

    # 占位符用于显示实时数据
    st_metric_stay = st.empty()
    st_metric_switch = st.empty()

# 绘图占位符
with col_sim_plot:
    st.subheader("Winning Frequency Convergence (Law of Large Numbers)")
    plot_placeholder = st.empty()

if st.button(f"🚀 **开始** 实时动态模拟 (N={num_trials})", key="run_sim_dynamic"):

    # 初始化绘图数据
    trials_list = []
    stay_freqs = []
    switch_freqs = []

    # 初始化统计指标
    final_stay_freq = 0
    final_switch_freq = 0

    # 运行模拟迭代器
    for i, stay_freq, switch_freq in simulation_iterator(num_trials):

        # 记录数据
        trials_list.append(i)
        stay_freqs.append(stay_freq)
        switch_freqs.append(switch_freq)

        # 仅在 Streamlit 刷新间隔内更新绘图 (例如每 50 步或每 10% 更新一次)
        if i % 50 == 0 or i == num_trials:
            # --- 1. 更新统计指标 ---
            final_stay_freq = stay_freq * 100
            final_switch_freq = switch_freq * 100

            with st_metric_stay.container():
                st.metric(
                    "坚持策略 (不切换) 实时获奖频率",
                    f"{final_stay_freq:.2f}%",
                    delta=f"当前试验次数: {i}"
                )
            with st_metric_switch.container():
                st.metric(
                    "切换策略 实时获奖频率",
                    f"{final_switch_freq:.2f}%",
                    delta=f"当前试验次数: {i}"
                )

            # --- 2. 更新绘图 ---

            # 使用 plt.figure() 确保每次迭代都创建一个新图表
            fig, ax = plt.subplots(figsize=(8, 5))

            ax.plot(trials_list, stay_freqs, label="Stay Strategy (Simulated)", color='#FF7F0E')
            ax.plot(trials_list, switch_freqs, label="Switch Strategy (Simulated)", color='#1F77B4')

            # 绘制理论概率的直线
            ax.axhline(1 / 3, color='#FF7F0E', linestyle='--', label='Theoretical (Stay): 33.33%')
            ax.axhline(2 / 3, color='#1F77B4', linestyle='--', label='Theoretical (Switch): 66.67%')

            ax.set_title(f"Monty Hall Problem: Convergence (N={i} / {num_trials})", fontsize=12)
            ax.set_xlabel("Number of Trials (N)")
            ax.set_ylabel("Cumulative Win Frequency")
            ax.set_xlim(0, num_trials)  # 固定 x 轴范围
            ax.set_ylim(0, 1)  # 固定 y 轴范围
            ax.legend(loc='lower right', fontsize=8)
            ax.grid(True, linestyle=':', alpha=0.6)

            # 使用占位符更新图表
            with plot_placeholder.container():
                st.pyplot(fig)
                plt.close(fig)  # 关键：关闭图形，释放内存，避免警告

    st.success(f"模拟完成！总共运行了 {num_trials} 次。")

else:
    # 模拟未运行时，显示静态信息
    with col_sim_controls:
        st.markdown("点击 **开始** 按钮，观察曲线如何实时趋近理论值。")
    with col_sim_plot:
        st.markdown("等待模拟运行...")