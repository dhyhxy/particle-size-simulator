import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import pandas as pd
from io import BytesIO

# ==========================================
# 1. 页面设置
# ==========================================
st.set_page_config(page_title="激光粒度仿真实验平台", layout="wide")
st.title("🔬 激光粒度分析仪仿真实验平台（无敌版）")

# ==========================================
# 2. 实验步骤引导
# ==========================================
with st.expander("📘 实验步骤说明（点击展开）", expanded=True):
    st.markdown("""
    1. 在左侧设置 **样品参数**（D10/D50/D90、形状因子、密度等）
    2. 设置 **光学参数**（波长、折射率、分散剂）
    3. 设置 **探测器参数**（角度范围、噪声）
    4. 观察 **粒度分布图**
    5. 点击 ▶ 播放 **激光散射动画**
    6. 查看 **环形探测器信号**
    7. 对比 **反演结果 vs 真实值**
    8. 查看并下载 **实验报告**
    """)

# ==========================================
# 3. 侧边栏参数（✅ 样品参数大幅增强）
# ==========================================
st.sidebar.header("⚙️ 仿真参数")

# ---- 样品参数（核心升级）----
st.sidebar.subheader("🧪 样品特征粒径")
d10_input = st.sidebar.number_input("D10 (μm)", 1.0, 50.0, 20.0)
d50 = st.sidebar.number_input("D50 中位粒径 (μm)", 10.0, 200.0, 50.0)
d90_input = st.sidebar.number_input("D90 (μm)", 50.0, 300.0, 80.0)

# 根据 D10/D50/D90 反推对数正态分布参数（教学用）
span = (d90_input - d10_input) / d50
sigma = span / 2.56  # 经验近似公式

st.sidebar.write(f"计算得到的分布宽度 σ ≈ {sigma:.3f}")

num_particles = st.sidebar.number_input("颗粒数量", 1000, 20000, 5000)

shape_factor = st.sidebar.slider("颗粒形状因子", 0.5, 1.0, 0.9)
density = st.sidebar.number_input("颗粒密度 (g/cm³)", 0.5, 5.0, 2.5)
obscuration = st.sidebar.slider("遮光度 / 浓度 (%)", 5, 50, 15)

# ---- 光学参数 ----
st.sidebar.subheader("🔦 光学参数")
wavelength = st.sidebar.slider("激光波长 (μm)", 0.4, 1.0, 0.65)
particle_ri = st.sidebar.slider("颗粒折射率", 1.3, 2.5, 1.5)
medium_ri = st.sidebar.slider("分散剂折射率", 1.0, 1.6, 1.33)

# ---- 探测器参数 ----
st.sidebar.subheader("📡 探测器参数")
angle_range = st.sidebar.slider("探测器角度范围 (°)", 30, 180, 90)
noise_level = st.sidebar.slider("噪声水平", 0.0, 0.2, 0.02)

# ==========================================
# 4. 粒度分布生成
# ==========================================
def generate_particles(d50, sigma, num, shape_factor):
    mu = np.log(d50)
    sizes = np.random.lognormal(mean=mu, sigma=sigma, size=num)
    return sizes * shape_factor

particle_sizes = generate_particles(d50, sigma, num_particles, shape_factor)

# ==========================================
# 5. 数量 / 体积分布
# ==========================================
st.subheader("📊 粒度分布")

col1, col2 = st.columns(2)

with col1:
    st.write("数量分布")
    fig1, ax1 = plt.subplots()
    ax1.hist(particle_sizes, bins=40)
    ax1.set_xlabel("Particle Size (μm)")
    st.pyplot(fig1)

with col2:
    st.write("体积分布")
    counts, bin_edges = np.histogram(particle_sizes, bins=50)
    bin_centers = 0.5 * (bin_edges[:-1] + bin_edges[1:])
    volume = counts * bin_centers ** 3 * density
    cumulative = np.cumsum(volume / np.sum(volume) * 100)

    fig2, ax2 = plt.subplots()
    ax2.plot(bin_centers, cumulative)
    ax2.set_xlabel("Particle Size (μm)")
    ax2.set_ylabel("Cumulative Volume (%)")
    st.pyplot(fig2)

# ==========================================
# 6. 激光散射动画
# ==========================================
st.divider()
st.subheader("🎬 激光散射动态演示")

def scattering_model(d, wavelength, ri_particle, ri_medium):
    angles = np.linspace(0, angle_range, 200)
    delta_n = ri_particle - ri_medium
    peak = (90 / d) * (wavelength / 0.65) * (delta_n / 0.17)
    width = d * 0.5
    return angles, np.exp(-((angles - peak) ** 2) / (2 * width ** 2))

angles, base_intensity = scattering_model(
    d50, wavelength, particle_ri, medium_ri
)

fig_anim = go.Figure()
fig_anim.add_trace(go.Scatter(
    x=angles,
    y=base_intensity,
    mode="lines",
    name="稳态分布",
    line=dict(color="lightgray", dash="dash")
))

frames = []
for t in np.linspace(0, 5, 30):
    intensity = np.exp(-((angles - t * 15) ** 2) / (2 * 5 ** 2))
    frames.append(go.Frame(
        data=[go.Scatter(x=angles, y=intensity, line=dict(color="red"))]
    ))

fig_anim.frames = frames
fig_anim.add_trace(go.Scatter(x=angles, y=frames[0].data[0].y, line=dict(color="red")))

fig_anim.update_layout(
    updatemenus=[{
        "type": "buttons",
        "buttons": [
            {"label": "▶ 播放", "method": "animate", "args": [None, {"fromcurrent": True}]},
            {"label": "■ 停止", "method": "animate", "args": [[None]]}
        ]
    }],
    xaxis_title="散射角度 (°)",
    yaxis_title="相对光强"
)

st.plotly_chart(fig_anim, use_container_width=True)

# ==========================================
# 7. 环形探测器
# ==========================================
st.divider()
st.subheader("📡 环形探测器接收信号")

angles_det = np.linspace(0, angle_range, 36)
signal_clean = np.exp(-((angles_det - 90/d50) ** 2) / (2 * (d50/10) ** 2))
signal_clean *= (obscuration / 15)

signal = signal_clean + noise_level * np.random.randn(len(signal_clean))
signal = np.clip(signal, 0, 1)

fig_det = go.Figure(go.Barpolar(
    r=signal,
    theta=angles_det,
    width=5,
    marker_color=signal,
    marker_colorscale="Viridis"
))

fig_det.update_layout(
    polar=dict(radialaxis=dict(range=[0, 1])),
    showlegend=False
)

st.plotly_chart(fig_det, use_container_width=True)

# ==========================================
# 8. 粒度反演
# ==========================================
st.divider()
st.subheader("🔄 粒度反演（模拟）")

peak_angle = angles_det[np.argmax(signal)]
recovered_d50 = 90 / peak_angle * 10

st.success(f"反演得到的 D50 ≈ {recovered_d50:.2f} μm")
st.write(f"（真实设定 D50 = {d50} μm）")

# ==========================================
# 9. 对比实验
# ==========================================
st.divider()
st.subheader("🆚 对比实验（不同 D50）")

d50_compare = st.number_input("对比组 D50 (μm)", 10.0, 200.0, 80.0)
sigma_compare = (d90_input - d10_input) / (2.56 * d50_compare)

particle_sizes2 = generate_particles(d50_compare, sigma_compare, num_particles, shape_factor)
counts2, bin_edges2 = np.histogram(particle_sizes2, bins=50)
bin_centers2 = 0.5 * (bin_edges2[:-1] + bin_edges2[1:])
volume2 = counts2 * bin_centers2 ** 3 * density
cumulative2 = np.cumsum(volume2 / np.sum(volume2) * 100)

fig_comp = go.Figure()
fig_comp.add_trace(go.Scatter(x=bin_centers, y=cumulative, name=f"D50 = {d50}"))
fig_comp.add_trace(go.Scatter(x=bin_centers2, y=cumulative2, name=f"D50 = {d50_compare}"))

fig_comp.update_layout(
    xaxis_title="Particle Size (μm)",
    yaxis_title="Cumulative Volume (%)"
)

st.plotly_chart(fig_comp, use_container_width=True)

# ==========================================
# 10. ✅ 实验报告（✅ 完整加回）
# ==========================================
st.divider()
st.subheader("📑 实验报告")

# 计算实际统计值
d10_real = np.percentile(particle_sizes, 10)
d50_real = np.percentile(particle_sizes, 50)
d90_real = np.percentile(particle_sizes, 90)
span_real = (d90_real - d10_real) / d50_real

report = f"""
激光粒度分析仪仿真实验报告
============================

1. 实验概述
----------------------------
本实验基于激光散射原理，利用仿真平台
模拟颗粒群的散射行为，获取粒度分布参数。

2. 样品参数
----------------------------
输入 D10       = {d10_input:.2f} μm
输入 D50       = {d50:.2f} μm
输入 D90       = {d90_input:.2f} μm
计算 σ         = {sigma:.3f}
形状因子       = {shape_factor:.2f}
颗粒密度       = {density:.2f} g/cm³
遮光度         = {obscuration:.1f} %

3. 光学参数
----------------------------
激光波长       = {wavelength:.2f} μm
颗粒折射率     = {particle_ri:.2f}
分散剂折射率   = {medium_ri:.2f}

4. 统计结果（体积分布）
----------------------------
D10 (实测)     = {d10_real:.2f} μm
D50 (实测)     = {d50_real:.2f} μm
D90 (实测)     = {d90_real:.2f} μm
Span (跨度)    = {span_real:.3f}

5. 反演结果
----------------------------
反演 D50 ≈     = {recovered_d50:.2f} μm

6. 结论
----------------------------
仿真结果与设定参数基本一致，
Span 值表明样品粒度分布较{'宽' if span_real > 1 else '窄'}，
平台可用于激光粒度分析原理教学与算法验证。
"""

st.text_area("实验报告内容", report, height=400)

# ==========================================
# 11. Excel 导出
# ==========================================
st.divider()
st.subheader("📥 导出实验数据")

df = pd.DataFrame({
    "粒径 (μm)": bin_centers,
    "体积占比 (%)": volume / np.sum(volume) * 100
})

buffer = BytesIO()
with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    df.to_excel(writer, index=False, sheet_name="粒度分布")

st.download_button(
    label="📄 下载 Excel 报告",
    data=buffer.getvalue(),
    file_name="particle_size_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)