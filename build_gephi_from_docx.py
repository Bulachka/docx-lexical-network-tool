import re
import itertools
import argparse
from collections import Counter

import pandas as pd
import networkx as nx
from docx import Document


# ==================================================
# TERMINAL ARGUMENTS
# ==================================================

parser = argparse.ArgumentParser(
    description="Build lexical network from DOCX sources."
)

parser.add_argument(
    "--text_docx",
    type=str,
    default="Text_markup_Latin.docx",
    help="Path to tagged text DOCX file"
)

parser.add_argument(
    "--vocab_docx",
    type=str,
    default="Vocabulary Network.docx",
    help="Path to vocabulary DOCX file"
)

parser.add_argument(
    "--exclude_words",
    type=str,
    default="exclude_words.txt",
    help="Path to exclude words TXT file"
)

parser.add_argument(
    "--min_weight",
    type=int,
    default=5,
    help="Minimum edge weight threshold"
)

parser.add_argument(
    "--output_name",
    type=str,
    default="lexical_network",
    help="Base name for output files"
)

args = parser.parse_args()

TEXT_DOCX = args.text_docx
VOCAB_DOCX = args.vocab_docx
EXCLUDE_WORDS_FILE = args.exclude_words
MIN_WEIGHT = args.min_weight
OUTPUT_NAME = args.output_name


# ==================================================
# COLORS
# ==================================================

CLUSTER_COLORS = {
    0: "red",
    1: "blue",
    2: "green",
    3: "purple",
    4: "orange",
    5: "brown",
}

COLOR_HEX = {
    "red": "#ff4d4d",
    "blue": "#4d79ff",
    "green": "#4dff88",
    "purple": "#b84dff",
    "orange": "#ff944d",
    "brown": "#b87333",
    "grey": "#999999",
}


# ==================================================
# HELPERS
# ==================================================

def load_windows_from_text_docx(path: str):
    """Read text and split by <ID>...</ID> tags into windows."""
    doc = Document(path)
    full_text = "\n".join(p.text for p in doc.paragraphs)
    parts = re.split(r"</?[A-Z]+[0-9]+>", full_text)
    return [w.strip() for w in parts if w.strip()]


def is_heading(line: str) -> bool:
    """Check if line is a cluster heading."""
    s = line.strip()

    if not s:
        return False

    if "*" in s:
        return False

    return " " in s and s.upper() == s


def load_vocab_from_docx(path: str):
    """Load vocabulary clusters from DOCX."""
    doc = Document(path)
    lines = [p.text.strip() for p in doc.paragraphs]

    clusters_raw = []
    cur = []

    for ln in lines:
        if ln:
            cur.append(ln)
        else:
            if cur:
                clusters_raw.append(cur)
                cur = []

    if cur:
        clusters_raw.append(cur)

    clusters = []

    for raw in clusters_raw:
        filtered = [ln for ln in raw if not is_heading(ln)]
        if filtered:
            clusters.append(filtered)

    return clusters


def load_exclude_words(path: str):
    """Load excluded words."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return {line.strip().lower() for line in f if line.strip()}
    except FileNotFoundError:
        print(f"Exclude file not found: {path}")
        return set()


def build_stem_info(clusters, cluster_colors):
    """Prepare regex patterns and metadata."""
    stem_info = []
    canonical_meta = {}

    for ci, cluster in enumerate(clusters):

        cluster_name = f"cluster_{ci}"
        color_name = cluster_colors[ci % len(cluster_colors)]

        for item in cluster:

            stem_clean = re.split(r"\s*\(.*\)\s*", item)[0].strip()
            # spelling variants of one stem: "sanguin*|sangvin*" -> one node
            variants = [v.strip() for v in stem_clean.split("|") if v.strip()]
            has_star = variants[0].endswith("*")
            base = variants[0].rstrip("*")
            canonical = base.lower()

            alts = []
            for v in variants:
                b = v.rstrip("*")
                alts.append(rf"{re.escape(b)}\w*" if v.endswith("*") else rf"{re.escape(b)}\b")
            regex = r"\b(?:" + "|".join(alts) + ")"

            stem_info.append({
                "stem": stem_clean,
                "base": base,
                "canonical": canonical,
                "cluster": cluster_name,
                "color": color_name,
                "regex": regex,
            })

            if canonical not in canonical_meta:
                canonical_meta[canonical] = (cluster_name, color_name)

    return stem_info, canonical_meta


# ==================================================
# MAIN
# ==================================================

def main():

    print("Loading files...")

    exclude_words = load_exclude_words(EXCLUDE_WORDS_FILE)
    windows = load_windows_from_text_docx(TEXT_DOCX)
    clusters = load_vocab_from_docx(VOCAB_DOCX)

    print(f"Windows: {len(windows)}")
    print(f"Clusters: {len(clusters)}")

    stem_info, canonical_meta = build_stem_info(clusters, CLUSTER_COLORS)

    print(f"Raw stems: {len(stem_info)}")
    print(f"Canonical nodes: {len(canonical_meta)}")

    pair_counts = Counter()
    node_counts = Counter()

    # ------------------------------------------
    # COUNT OCCURRENCES
    # ------------------------------------------

    for w in windows:

        w = re.sub(r"\b(?:" + "|".join(map(re.escape, exclude_words)) + r")\b", " ", w, flags=re.IGNORECASE)

        present = set()

        for info in stem_info:

            if re.search(info["regex"], w, flags=re.IGNORECASE):

                if info["canonical"] in exclude_words:
                    continue

                present.add(info["canonical"])

        for node in present:
            node_counts[node] += 1

        for a, b in itertools.combinations(sorted(present), 2):
            pair_counts[(a, b)] += 1

    # REQUIRED PRINTS
    print(f"All pairs (non-zero): {len(pair_counts)}")

    max_weight = max(pair_counts.values(), default=0)
    print(f"Max pair weight: {max_weight}")

    # ------------------------------------------
    # BUILD EDGE TABLE
    # ------------------------------------------

    rows = []

    for (a, b), cnt in pair_counts.items():

        if cnt < MIN_WEIGHT:
            continue

        cluster1, color1 = canonical_meta.get(a, ("unknown", "grey"))
        cluster2, color2 = canonical_meta.get(b, ("unknown", "grey"))

        rows.append([a, color1, b, color2, cnt])

    df_edges = pd.DataFrame(
        rows,
        columns=["stem1", "cluster1", "stem2", "cluster2", "weight"]
    )

    if not df_edges.empty:
        df_edges = df_edges.sort_values(by="weight", ascending=False)

    edges_path = f"{OUTPUT_NAME}_edges_gt{MIN_WEIGHT}.csv"
    df_edges.to_csv(edges_path, index=False, encoding="utf-8")

    print(f"Saved: {edges_path}")

    if df_edges.empty:
        print("No edges passed threshold.")
        return

    # REQUIRED PRINT
    nodes_in_edges = set(df_edges["stem1"]) | set(df_edges["stem2"])
    print(f"Nodes used in edges: {len(nodes_in_edges)}")

    # ------------------------------------------
    # BUILD GRAPH
    # ------------------------------------------

    G = nx.Graph()

    min_freq = min(node_counts.values())
    max_freq = max(node_counts.values())

    for node, freq in node_counts.items():

        if node not in nodes_in_edges:
            continue

        cluster_name, color_name = canonical_meta.get(
            node,
            ("unknown", "grey")
        )

        hex_color = COLOR_HEX.get(color_name, "#999999")

        r = int(hex_color[1:3], 16)
        g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)

        if max_freq > min_freq:
            size = 10 + (freq - min_freq) / (max_freq - min_freq) * 40
        else:
            size = 20

        G.add_node(
            node,
            label=node,
            cluster=color_name,
            freq=freq,
            viz={
                "color": {"r": r, "g": g, "b": b},
                "size": size
            }
        )

    for _, row in df_edges.iterrows():

        s1 = str(row["stem1"])
        s2 = str(row["stem2"])
        w = float(row["weight"])

        if s1 in G and s2 in G:
            G.add_edge(s1, s2, weight=w)

    gexf_path = f"{OUTPUT_NAME}_core_gt{MIN_WEIGHT}.gexf"
    nx.write_gexf(G, gexf_path)

    print(f"Saved: {gexf_path}")
    print("Done.")


if __name__ == "__main__":
    main()