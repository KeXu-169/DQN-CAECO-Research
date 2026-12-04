"""Danh gia 1 chinh sach tren N episode, tra ve chi so theo tung episode (dinh nghia giong luan van)."""
import numpy as np
def run_episodes(policy, make_env, n=200, seed=99):
    rows = []
    for ep in range(n):
        env = make_env(); s, _ = env.reset(seed=seed + ep); policy.reset(); done = False
        R = calls = dm = dup = timely = warn = warn_p0 = dang = dang_p3 = 0; acts = [0, 0, 0, 0]
        while not done:
            a = policy(s); risk = round(s[0] * 2); cd = s[5]
            acts[a] += 1
            if a > 0: calls += 1
            if risk == 2: dang += 1; dang_p3 += (a == 3); dm += (a == 0)
            if a > 0 and risk > 0 and cd > 0.125: timely += 1
            if a > 0 and cd < 0.125: dup += 1
            if risk == 1: warn += 1; warn_p0 += (a == 0)
            s, r, te, tr, _ = env.step(a); R += r; done = te or tr
        rows.append(dict(ep=ep, reward=R, cloud_calls=calls, danger_missed=dm, duplicate=dup, timely=timely,
                         warn_steps=warn, p0_in_warning=warn_p0, danger_steps=dang, p3_on_danger=dang_p3,
                         P0=acts[0], P1=acts[1], P2=acts[2], P3=acts[3]))
    return rows
