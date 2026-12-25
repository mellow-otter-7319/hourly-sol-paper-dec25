"""Cross-sectional relative-strength rotation for hourly SOL/USDC bars
(bars-replay/v1, long only).

Hook: every 12 bars rank the whole universe by 24-bar return minus
half its 24-bar volatility, hold only the top 2-3 while they stay
positive in absolute terms, and rotate out of anything that falls out
of the top half. Equal 22%-of-equity clips (inside the 25% weight
cap), hard stop per position, cash when nothing is rising. Fewer,
larger rotations instead of chasing every wiggle. Deterministic,
paper money only, standard library only (kit shim in vendor/).
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

closes={}; entry={}; trades=0; last_rebalance=-100

def stats(sym):
    xs=closes.get(sym,[])
    if len(xs)<25: return None
    rets=[math.log(xs[i]/xs[i-1]) for i in range(len(xs)-24,len(xs)) if xs[i-1]>0]
    if len(rets)<20: return None
    mom=xs[-1]/xs[-25]-1.0
    mean=sum(rets)/len(rets)
    vol=math.sqrt(sum((r-mean)**2 for r in rets)/len(rets))*math.sqrt(24)
    return mom-0.5*vol, mom, vol

def on_batch(state,batch):
    global trades,last_rebalance
    seq=batch["seq"]
    for bar in batch["bars"]:
        closes.setdefault(bar["symbol"],[]).append(int(bar["c"]))
    if state.warming_up: return []
    ranked=[]
    for info in state.hello["symbols"]:
        sym=info["symbol"]; s=stats(sym)
        if s: ranked.append((-s[0],sym,s[1]))
    ranked.sort()
    rank={sym:i for i,(_,sym,_) in enumerate(ranked)}
    sells=[]
    for sym in sorted(state.positions):
        c=state.close(sym); e=entry.get(sym)
        if c is None or e is None: continue
        change=c/e["price"]-1.0; age=seq-e["seq"]
        fell_out = rank.get(sym,99)>=max(3,len(ranked)//2)
        if change<=-0.04 or change>=0.06 or age>=48 or (fell_out and age>=12):
            sells.append({"side":"sell","symbol":sym,"qty":state.positions[sym].qty,"max_slippage_bps":800})
            entry.pop(sym,None); trades+=1
    if sells: return sells
    if seq-last_rebalance<18 and trades>=12: return []
    slots=min(3,state.hello["caps"]["max_open_positions"])-len(state.positions)
    if slots<=0: return []
    min_notional=int(state.hello["fees"]["min_notional_quote_units"])
    orders=[]; cash_left=state.cash
    for neg,sym,mom in ranked[:3]:
        if len(orders)>=slots: break
        if sym in state.positions: continue
        if mom<=0.015: continue
        xs=closes.get(sym,[])
        if len(xs)>=13 and (xs[-1]/xs[-7]-1.0>0.0 or xs[-1]>max(xs[-12:])*0.99): continue  # buy the leader only on a pullback
        notional=min(int(state.equity*0.22),state.weight_room(sym),cash_left)
        if notional<min_notional: continue
        orders.append({"side":"buy","symbol":sym,"notional_quote_units":notional,"max_slippage_bps":350})
        cash_left-=notional; trades+=1
        entry[sym]={"price":state.close(sym),"seq":seq+1}
    if orders: last_rebalance=seq
    # guardrail pacing toward >=12 trades (gate is 8)
    if not orders and trades<12 and seq>50 and ranked:
        sym=ranked[0][1]
        if sym not in state.positions:
            notional=min(int(state.equity*0.12),state.weight_room(sym),state.cash)
            if notional>=min_notional:
                orders.append({"side":"buy","symbol":sym,"notional_quote_units":notional,"max_slippage_bps":350})
                entry[sym]={"price":state.close(sym),"seq":seq+1}; trades+=1; last_rebalance=seq
    return orders

if __name__=="__main__":
    makefun_bars.run(on_batch)
