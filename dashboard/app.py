import csv
import pandas as pd
import streamlit as st
import charts
from simulator import POLICIES, analyze
from workloads import generate, parse

st.set_page_config(page_title="CacheLab", page_icon="▦", layout="wide")


def download(frame, name):
    st.download_button("Download " + name + " CSV", frame.to_csv(index=False),
                       name + ".csv", "text/csv")


def compare(title, data):
    st.subheader(title)
    frame = pd.DataFrame.from_dict(data, orient="index")
    chart_data = frame.rename(columns={"hit_rate":"Hit", "miss_rate":"Miss"})
    st.plotly_chart(charts.comparison(chart_data), key=title)
    st.dataframe(frame[["hits","misses","evictions","amat"]].rename(columns={"amat":"AMAT (ns)"}))
    download(frame.rename_axis("Configuration").reset_index(), title.lower())


with st.sidebar:
    st.header("Cache configuration")
    capacity = st.selectbox("Capacity (bytes)", [2**i for i in range(18)], index=10)
    blocks = [2**i for i in range(18) if 1 <= capacity / 2**i <= 4096]
    block = st.selectbox("Block size (bytes)", blocks, index=blocks.index(min(64, capacity)))
    count = capacity // block
    orgs = ["Direct mapped", "Fully associative"]
    if count >= 4:
        orgs.append("Set associative")
    org = st.radio("Organization", orgs)
    middle = 2
    if org == "Set associative":
        middle = st.selectbox("Ways per set", [2**i for i in range(1, count.bit_length()-1)])
    ways = {"Direct mapped":1, "Fully associative":count, "Set associative":middle}[org]
    policy = st.selectbox("Replacement policy", POLICIES)
    st.caption(f"{count} lines · {count // ways} sets · {ways} way(s)")
    with st.expander("Timing model"):
        hit = st.number_input("Hit time (ns)", 0.0, 1e9, 1.0)
        penalty = st.number_input("Additional miss penalty (ns)", 0.0, 1e9, 100.0)
    st.header("Workload")
    kind = st.selectbox("Access pattern", ["Sequential","Random","Repeated","Strided","Custom","CSV"])
    seed = st.number_input("Random seed", 0, 2**32-1, 42)
    stride, span, n, source = 4, 64, 0, ""
    if kind == "Custom":
        source = st.text_area("Decimal or hex addresses", "0, 4, 0, 8, 0")
    elif kind == "CSV":
        file = st.file_uploader("One address per row", type="csv")
        source = file.getvalue() if file else b""
    else:
        n = st.number_input("Accesses", 1, 100000, 512)
        if kind == "Random":
            span = st.number_input("Address range (bytes)", 1, 2**32, 8192)
        elif kind == "Repeated":
            span = st.number_input("Words in repeating loop", 1, 100000, 32)
        elif kind == "Strided":
            stride = st.number_input("Stride (bytes)", 1, 2**32, 64)
        else:
            st.caption("Read consecutive 4-byte words from address zero.")
    run = st.button("Run Simulation", type="primary", width="stretch")

st.caption("CACHELAB    /    MEMORY PERFORMANCE ANALYZER")
st.title("CacheLab")
st.write("Trace a read through a single-level cache. Compare mapping and replacement choices.")
st.caption("Simulated timings only · No measurements of your CPU · Each run starts empty.")
config = (capacity, block, ways, policy, seed, hit, penalty, middle)
signature = (config, kind, n, stride, span, source, org)
if run or ("saved" not in st.session_state and kind == "Sequential"):
    try:
        if kind == "CSV":
            if len(source) > 4_000_000:
                raise ValueError("Upload a CSV under 4 MB.")
            trace = parse(source.decode("utf-8-sig"), True)
        elif kind == "Custom":
            trace = parse(source)
        else:
            trace = generate(kind, n, seed, stride, span)
        with st.spinner("Running C17 simulations…"):
            st.session_state.saved = signature, analyze(trace, *config)
    except (ValueError, OSError, RuntimeError, csv.Error) as error:
        st.error(str(error))
        st.stop()
if "saved" not in st.session_state or signature != st.session_state.saved[0]:
    st.info("Select Run Simulation to calculate results for these settings.")
    st.stop()

result, policies, layouts = st.session_state.saved[1]
st.subheader(f"{kind}  /  {org}  /  {policy}")
for column, key in zip(st.columns(4), ["accesses","hits","misses","evictions"]):
    column.metric(key.title(), f"{result[key]:,}", border=True)
for column, key, label in zip(st.columns(3), ["hit_rate","miss_rate","amat"],
                              ["Hit rate","Miss rate","AMAT (ns)"]):
    column.metric(label, format(result[key], ".3f" if key == "amat" else ".2%"), border=True)

events = pd.DataFrame(result["events"], columns=["Address","Set","Way","Tag","Result","Evicted tag"])
events.insert(0, "Step", range(1, len(events)+1))
note = f"Showing the first {len(events):,} accesses. Metrics and final state use the entire trace."
overview, access, cache, comparisons = st.tabs(["Overview","Access analysis","Cache explorer","Comparisons"])
with overview:
    left, right = st.columns([2,3])
    left.subheader("Outcomes")
    left.plotly_chart(charts.rates(result))
    right.subheader("Cumulative hit rate")
    right.plotly_chart(charts.cumulative(events))
    right.caption(note)
    st.write(f"AMAT = {hit:g} ns + {result['miss_rate']:.4%} × {penalty:g} ns")
    summary = dict(workload=kind, capacity_bytes=capacity, block_bytes=block, ways=ways,
                   policy=policy, seed=seed, hit_ns=hit, penalty_ns=penalty)
    summary.update({k:v for k,v in result.items() if k not in ("events","lines")})
    download(pd.DataFrame([summary]), "summary")
with access:
    st.caption(note)
    st.plotly_chart(charts.timeline(events))
    st.dataframe(events, hide_index=True)
    download(events, "accesses")
with cache:
    st.subheader("Final cache lines")
    lines = pd.DataFrame(result["lines"], columns=["Set","Way","Valid","Tag","Inserted","Last used"])
    st.progress(lines.Valid.mean(), text=f"{lines.Valid.sum()} of {count} lines occupied")
    st.caption("Sets and ways start at zero. Timestamps are access numbers. Empty tags mark unused lines.")
    st.dataframe(lines, hide_index=True, column_config={"Valid":st.column_config.ProgressColumn(
        "Valid", min_value=0, max_value=1)})
    download(lines, "lines")
with comparisons:
    st.caption("Same trace, capacity, block size and timing. Single-way sets have no victim choice.")
    a, b = st.columns(2)
    with a:
        compare("Policies", policies)
    with b:
        compare("Organizations", layouts)
