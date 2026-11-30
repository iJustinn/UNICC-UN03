import pandas as pd, sys
d = pd.read_csv(sys.argv[1])
ind = ["mmr_2023","abr_2024","unmet_fp","ipv12m"]
for c in ind:
    s = d[c]; d[c+"_n"] = ((s - s.min())/(s.max()-s.min())).fillna(((s - s.min())/(s.max()-s.min())).median())
d["need"] = d[[c+"_n" for c in ind]].mean(axis=1).round(3)
d["missing"] = d[ind].isna().sum(axis=1)
d["need_rank"] = d.need.rank(ascending=False).astype(int)
cols=["need_rank","iso3","country","income","need","mmr_2023","abr_2024","unmet_fp","fgm","ipv12m","internet_2024","english","missing"]
print(d.sort_values("need",ascending=False)[cols].to_string(index=False))
d.sort_values("need",ascending=False)[cols+["region","unmet_yr","fgm_yr","ipv_yr"]].to_csv(sys.argv[2],index=False)
