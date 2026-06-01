import pandas as pd
import matplotlib.pyplot as plt

def generate_weight_chart() -> str:
    """
    读取本地体重CSV数据，生成一张极简主义、低饱和度莫兰迪色系的体重趋势图，并保存为图片。
    返回: 生成的图片绝对路径
    """
    if not os.path.exists(WEIGHT_FILE):
        return "暂无体重数据，请先记录几天体重吧！"
    
    # 1. 读取数据并处理
    df = pd.read_csv(WEIGHT_FILE)
    if len(df) == 0:
        return "体重档案空空如也，快去称重吧！"
    
    # 去重，每天只保留最后一次记录
    df = df.drop_duplicates(subset=['date'], keep='last')
    # 只取最近 7 天的数据展示
    df = df.tail(7)
    
    # 2. 开始画图 (设定画布大小)
    fig, ax = plt.subplots(figsize=(8, 5), facecolor='#F4F5F7') # 柔和的浅灰背景
    ax.set_facecolor('#F4F5F7')
    
    # 3. 绘制极简折线 (莫兰迪蓝灰色 #8E9AAF，加粗加平滑感)
    ax.plot(df['date'], df['weight'], color='#8E9AAF', linewidth=2.5, 
            marker='o', markersize=6, markerfacecolor='#111111', markeredgewidth=0)
    
    # 4. 高级留白与去噪 (去掉顶部和右侧的边框，弱化其余边框)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#CCCCCC')
    ax.spines['bottom'].set_color('#CCCCCC')
    
    # 5. 优化字体与网格 (仅保留极其淡化的水平参考线，营造悬浮呼吸感)
    ax.grid(axis='y', linestyle='--', alpha=0.3, color='#999999')
    ax.tick_params(colors='#666666', labelsize=10)
    
    # 6. 数据点上方标注数字
    for i, txt in enumerate(df['weight']):
        ax.annotate(f"{txt}kg", (df['date'].iloc[i], df['weight'].iloc[i]),
                    textcoords="offset points", xytext=(0,10), ha='center', 
                    color='#333333', fontsize=9, fontweight='bold')
    
    plt.title("Weight Trend (Last 7 Days)", color='#333333', fontsize=14, pad=20, loc='left')
    plt.tight_layout()
    
    # 7. 保存图片
    chart_path = os.path.join(DATA_DIR, "current_trend.png")
    plt.savefig(chart_path, dpi=200, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    
    return chart_path
