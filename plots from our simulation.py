# -*- coding: utf-8 -*-
"""
Created on Wed Aug 13 17:26:05 2025

@author: elcha
"""
import matplotlib.pyplot as plt
import pandas as pd
import re
import numpy as np

#%% read the DataFrames

filename = 'Tolal.pkl'
name = filename[:-4]  # without ".pkl"
total_runtime_df = pd.read_pickle(f"{filename}")
total_runtime_df = total_runtime_df.sort_values(by='HyperX', ascending=True)


#%% Simple Gragh:

plt.figure(dpi = 500)
plt.plot(total_runtime_df["file"], total_runtime_df["fat tree"], "o", label="Fat Tree", color="#1f77b4", ms=6) # כחול עמוק
plt.plot(total_runtime_df["file"], total_runtime_df["DragonFly+"], "o", label="DragonFly+", color="#ff7f0e", ms=2.5) # כתום בוהק
plt.plot(total_runtime_df["file"], total_runtime_df["HyperX"], "o", label="HyperX", color="#2ca02c", ms=3) # ירוק חי (דומה לקיים)

plt.xlabel("Transport Matrix")
plt.ylabel("Overhead Communication")
plt.title(f"Overhead Communication of Topologie - {name}")
plt.legend()
plt.grid(True, axis="y")
plt.tight_layout()
plt.xticks([])
plt.yscale('log')
    
safe_title = re.sub(r'[\\/*?:"<>|]', "_", plt.gca().get_title())
filename = f"plots - overhead communication/{safe_title}.png"
# title = plt.gca().get_title()
# filename = f"plots/Overhead_Communication_of_Topologie_{name}.png"
plt.savefig(filename, dpi=300, bbox_inches="tight")
plt.show()
plt.close()

#%% split by num of GPUs:

def extract_world_size(file_name):
    match = re.search(r'world_size(\d+)', file_name)
    if match:
        return int(match.group(1))
    return None 

dfs_by_world_size = {
    key: group 
    for key, group in total_runtime_df.groupby(total_runtime_df['file'].apply(extract_world_size))
}

large_group_dfs = {
    key: sub_df 
    for key, sub_df in dfs_by_world_size.items() 
    if len(sub_df) > 6
}

#%% arrenge the bins and plot:

# --- קבועים והגדרות ---
# שמות עמודות הטופולוגיה הרלוונטיות
TOPOLOGY_COLS = ["fat tree", "DragonFly+", "HyperX"] 
# מספר טווחי הזמנים הרצוי בכל גרף
NUM_BINS = 10
# ------------------------
ז
# נניח ש-large_group_dfs הוא המילון שהכנת בשלב הקודם
for size, sub_df in large_group_dfs.items():

    # 1. איסוף כל הערכים המספריים ל-Series אחד לצורך קביעת הטווחים
    all_values = pd.concat([sub_df[col] for col in TOPOLOGY_COLS])
    
    # סינון ערכים לא חיוביים (כדי למנוע שגיאות ב-log10)
    positive_values = all_values[all_values > 0]

    # בדיקה אם יש מספיק נתונים
    if positive_values.empty:
        print(f"Skipping world_size={size}: No positive runtime data found.")
        continue
        
    # 2. קביעת גבולות ה-Bins בסולם לוגריתמי
    min_val = positive_values.min()
    max_val = positive_values.max()
# 2. קביעת גבולות ה-Bins בסולם לוגריתמי
    # ... (קוד קודם שמחשב min_val ו-max_val) ...

    # ⭐ עדכון 1: חישוב SCALING_FACTOR באופן דינמי ⭐
    # מחשב את החזקה של 10 הקרובה לגודל המקסימלי (לדוגמה, 14 עבור 10^14)
    scaling_power = int(np.floor(np.log10(max_val)))
    
    # הפקטור שבו נחלק את המספרים בגרף (נרצה שהמקסימום יהיה קרוב ל-1000)
    power_to_show = scaling_power - 3
    SCALING_FACTOR = 10**power_to_show 
    # ----------------------------------------------------

    bins = np.logspace(np.log10(min_val), np.log10(max_val), NUM_BINS + 1)
    # ... (שאר קוד יצירת Bins) ...
    # מוסיפים סטייה קטנה לערך המקסימלי כדי לכלול את כל הנתונים ב-bin האחרון
    bins[-1] = bins[-1] * 1.0000001 

    # 3. הכנת DataFrame חדש לספירת המטריצות
    plot_data = pd.DataFrame()

    # ... קוד קודם שמחשב plot_data עבור הטופולוגיה הראשונה ...
    
    # 4. ספירת השורות (מטריצות) בכל bin עבור כל טופולוגיה
    plot_data = pd.DataFrame()
    
    # 📝 נשמור את האינדקס המקורי (Intervals) מהחישוב הראשון 
    original_bins_intervals = None 

    for topology in TOPOLOGY_COLS:
        # pd.cut מחלק את העמודה ל-bins שהוגדרו ו-value_counts סופר את התדירות
        counts = pd.cut(sub_df[topology], bins=bins, right=True, include_lowest=True).value_counts().sort_index()
        plot_data[topology] = counts
        
        # שמירה של אינדקס ה-Intervals המקורי
        if original_bins_intervals is None:
            original_bins_intervals = counts.index
            

    # 5. (תיקון!) קיצור שמות ה-Bins ויישום החילוק
    # חלוקת גבולות ה-Bins בסדר הגודל שחושב (SCALING_FACTOR)
    plot_data.index = [
        # הפורמט: הצגת מספר שלם (0f) ללא חזקות.
        # ⭐ השתמש ב-original_bins_intervals במקום plot_data.index ⭐
        f"[{b.left / SCALING_FACTOR:.0f} - {b.right / SCALING_FACTOR:.0f})" 
        for b in original_bins_intervals
    ]
    # ------------------------------------
    # 6. יצירת הגרף (שלב הגרפיקה)
    # ------------------------------------
    plt.figure(figsize=(10, 6), dpi=500)

    # יצירת גרף העמודות המקובץ ישירות מה-DataFrame המחושב
    ax = plot_data.plot(kind='bar', ax=plt.gca(), colormap='viridis') 

    plt.title(f"Traffic Matrix Count per Overhead-Communication-Range for a Network of {size} GPUs")
    plt.xlabel(f"Overhead Communication Bins (times $10^{{{int(np.log10(SCALING_FACTOR))}}}$)")
    plt.ylabel("Number of Transport Matrices")
    
    # סיבוב תוויות ציר ה-X לקריאה טובה יותר
    plt.xticks(rotation=45, ha='right')
    
    plt.legend(title="Topology")
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    # 7. שמירת הקובץ
    # יצירת כותרת קובץ בטוחה
    safe_title = re.sub(r'[\\/*?:"<>|]', "_", f"Overhead_Distribution_world_size_{size}")
    filename = f"plots - overhead communication/{safe_title}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()
    
print("✅ כל הגרפים נוצרו ונשמרו בהצלחה!")

#%%

# --- קבועים והגדרות ---
TOPOLOGY_COLS = ["fat tree", "DragonFly+", "HyperX"] 
NUM_BINS = 10 # מספר טווחי הזמנים הרצוי בכל גרף
# ------------------------

# 1. שלב מקדים: חישוב Bins ו-SCALING_FACTOR גלובליים (Global Min/Max)
global_min_val = float('inf')
global_max_val = float('-inf')

# עוברים על כל ה-DataFrames כדי למצוא את המינימום והמקסימום המוחלטים
for size, sub_df in large_group_dfs.items():
    all_values = pd.concat([sub_df[col] for col in TOPOLOGY_COLS])
    positive_values = all_values[all_values > 0]
    
    if not positive_values.empty:
        global_min_val = min(global_min_val, positive_values.min())
        global_max_val = max(global_max_val, positive_values.max())

# בדיקה: אם לא נמצאו נתונים חיוביים
if global_min_val == float('inf'):
    raise ValueError("No positive runtime data found across all DataFrames to establish a global scale.")

# 2. חישוב ה-Bins המאוחדים (Unified Bins)
unified_bins = np.logspace(np.log10(global_min_val), np.log10(global_max_val), NUM_BINS + 1)
# מוסיפים סטייה קטנה כדי לכלול את הערך המקסימלי
unified_bins[-1] = unified_bins[-1] * 1.0000001 

# 3. חישוב פקטור הסקאלה הגלובלי (Global Scaling Factor)
scaling_power = int(np.floor(np.log10(global_max_val)))
# קובעים את החזקה כך שהמספרים בגרף יהיו עד סביבות 1000 (power_to_show)
power_to_show = scaling_power - 3 
SCALING_FACTOR = 10**power_to_show 

# ----------------------------------------------------------------------
# --- לולאה ליצירת גרפים ---
# ----------------------------------------------------------------------
for size, sub_df in large_group_dfs.items():

    # 4. הגדרת Bins לשימוש (ה-Bins המאוחדים שחושבו גלובלית)
    bins = unified_bins 
    
    # 5. הכנת DataFrame חדש לספירת המטריצות
    plot_data = pd.DataFrame()
    original_bins_intervals = None 

    # 6. ספירת השורות (מטריצות) בכל bin עבור כל טופולוגיה
    for topology in TOPOLOGY_COLS:
        # pd.cut משתמש ב-unified_bins
        counts = pd.cut(sub_df[topology], bins=bins, right=True, include_lowest=True).value_counts().sort_index()
        plot_data[topology] = counts
        
        if original_bins_intervals is None:
            original_bins_intervals = counts.index
            

    # 7. עיצוב שמות ה-Bins (התוויות בציר X)
    # שימוש ב-SCALING_FACTOR הגלובלי לקיצור התוויות
    plot_data.index = [
        f"[{b.left / SCALING_FACTOR:.0f} - {b.right / SCALING_FACTOR:.0f})" 
        for b in original_bins_intervals
    ]
    
    # ------------------------------------
    # 8. יצירת הגרף (שלב הגרפיקה)
    # ------------------------------------
    plt.figure(figsize=(10, 6), dpi=500)

    # יצירת גרף העמודות המקובץ
    ax = plot_data.plot(kind='bar', ax=plt.gca(), colormap='viridis') 

    # כותרת הגרף
    plt.title(
    f"Topology Performance Comparison:\nTraffic Matrices Count per Overhead Communication Range for a Network of {size} GPUs", 
    pad=20  # שנה את המספר (ברירת המחדל היא 6.0)
)
    
    # כותרת ציר X: שימוש ב-power_to_show הגלובלי
    plt.xlabel(f"Overhead Communication Time Bins ($\\times 10^{{{power_to_show}}}$)")
    
    plt.ylabel("Number of Matrices (Count)")
    
    # סיבוב תוויות ציר ה-X לקריאה טובה יותר
    plt.xticks(rotation=45, ha='right')
    
    plt.legend(title="Topology")
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    # 9. שמירת הקובץ
    safe_title = re.sub(r'[\\/*?:"<>|]', "_", f"Overhead_Distribution_world_size_{size}")
    filename = f"plots - overhead communication/{safe_title}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()
    
print("✅ כל הגרפים נוצרו ונשמרו בהצלחה!")