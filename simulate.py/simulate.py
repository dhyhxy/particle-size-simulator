import numpy as np
import matplotlib.pyplot as plt

# ============================================
# 1. 生成真实粒度分布（对数正态）
# ============================================
def generate_particle_distribution(
    num_particles=5000,
    d50=50,        # 中位粒径 μm
    sigma=0.4,     # 分布宽度
    d_min=1,
    d_max=300
):
    """
    生成对数正态分布的颗粒粒径
    """
    # 对数正态分布参数
    mu = np.log(d50)

    sizes = np.random.lognormal(mean=mu, sigma=sigma, size=num_particles)

    # 截断到合理范围
    sizes = sizes[(sizes >= d_min) & (sizes <= d_max)]

    return sizes

# ============================================
# 2. 计算体积分布（激光粒度仪核心）
# ============================================
def volume_distribution(sizes, bins=50):
    """
    将数量分布转换为体积分布
    """
    hist, bin_edges = np.histogram(sizes, bins=bins)
    bin_centers = 0.5 * (bin_edges[:-1] + bin_edges[1:])

    volume = hist * bin_centers**3
    return bin_centers, volume

# ============================================
# 3. 主程序
# ============================================
if __name__ == "__main__":
    # 生成颗粒
    particle_sizes = generate_particle_distribution()

    # 体积分布
    d, vol = volume_distribution(particle_sizes)

    # ---------- 绘图 ----------
    plt.figure(figsize=(10, 4))

    # 图 1：数量分布
    plt.subplot(1, 2, 1)
    plt.hist(particle_sizes, bins=40)
    plt.xlabel("Particle Size (μm)")
    plt.ylabel("Number Count")
    plt.title("Number Distribution")

    # 图 2：体积分布（激光粒度仪标准）
    plt.subplot(1, 2, 2)
    plt.plot(d, vol)
    plt.xlabel("Particle Size (μm)")
    plt.ylabel("Volume")
    plt.title("Volume Distribution (Laser Standard)")
    plt.grid(True)

    plt.tight_layout()
    plt.show()

    print("✅ 粒度分布生成完成")
    print("颗粒总数：", len(particle_sizes))
    print("D50 ≈", np.median(particle_sizes), "μm")