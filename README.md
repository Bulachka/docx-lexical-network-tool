# Lexical Network Builder

A Python script for constructing weighted lexical co-occurrence networks from annotated text corpora and structured vocabulary lists stored in DOCX format.

The script extracts lexical items from segmented text windows, calculates co-occurrence frequencies, filters relationships by a configurable threshold, and exports the resulting network for analysis in tools such as Gephi, Cytoscape, or NetworkX.

---

## Purpose

This tool was developed for historical and philological text analysis, especially for studying semantic fields, lexical clustering, and contextual associations within structured corpora.

Useful for:

- medieval and historical text corpora
- lexical-semantic network analysis
- vocabulary cluster exploration
- corpus-based co-occurrence studies
- humanities network visualisation workflows

---

## Input Files

### 1. Tagged Text DOCX

Example:

```text
<AB1>
word1 word2 word3
</AB1>

<AB2>
word2 word5 word8
</AB2>
```

Text is split into analysis windows using tags such as:

```text
<ID1> ... </ID1>
<AB12> ... </AB12>
```

Each window becomes one co-occurrence context.

### 2. Vocabulary DOCX

Clusters separated by blank lines:

```text
BODY PARTS
hand
arm
head

MOVEMENT
go*
walk
run
```

Rules:

- headings are automatically removed
- `*` means wildcard stem matching
- `go*` matches `go`, `goes`, `going`, etc.
- spelling variants of one stem can be joined with `|`, e.g. `sanguin*|sangvin*`; they are counted as one node, named after the first variant
- text inside parentheses is removed

### 3. Optional Exclude Words TXT

Example:

```text
and
the
of
is
```

Used to suppress unwanted nodes.

---

## Installation

Install required packages:

```bash
pip install pandas networkx python-docx
```

---

## Usage

```bash
python build_gephi_from_docx.py \
  --text_docx "Text_markup_Latin.docx" \
  --vocab_docx "Vocabulary Network.docx" \
  --exclude_words "exclude_words.txt" \
  --min_weight 5 \
  --output_name lexical_network
```

---

## Command Line Arguments

| Argument | Description | Default |
|---|---|---|
| `--text_docx` | Tagged corpus text file | `Text_markup_Latin.docx` |
| `--vocab_docx` | Vocabulary clusters file | `Vocabulary Network.docx` |
| `--exclude_words` | Stopword / exclude list | `exclude_words.txt` |
| `--min_weight` | Minimum co-occurrence weight | `5` |
| `--output_name` | Prefix for output files | `lexical_network` |

---

## Output Files

### CSV Edge List

`lexical_network_edges_gt5.csv`

Contains:

- node 1
- node 2
- cluster colors
- edge weight

### GEXF Graph File

`lexical_network_core_gt5.gexf`

Ready for:

- Gephi
- Cytoscape
- NetworkX re-import

---

## Console Output Example

```text
Windows: 245
Clusters: 8
Raw stems: 163
Canonical nodes: 142
All pairs (non-zero): 1536
Max pair weight: 15
Nodes used in edges: 19
Saved: lexical_network_edges_gt5.csv
Saved: lexical_network_core_gt5.gexf
Done.
```

---

## Methodology

1. Text is divided into windows using markup tags.
2. Vocabulary entries are matched against each window.
3. Words appearing in the same window are linked.
4. Edge weight = number of shared windows.
5. Low-frequency edges are removed using `--min_weight`.
6. Isolated nodes are excluded from final graph.
7. Node size reflects corpus frequency.

---

## Use Cases

- lexical field mapping
- semantic proximity studies
- manuscript language comparison
- corpus exploration
- diachronic vocabulary studies
- historical network analysis

---

## Author

**Aliaksandra Valodzina**

Written as part of her work at the **Austrian Academy of Sciences**, **Institute for Medieval Research (IMAFO)**, within the Cluster of Excellence **"EurAsian Transformations"**.

---

## License

MIT License

Copyright (c) 2026 Aliaksandra Valodzina

Developed as part of work at the Austrian Academy of Sciences, Institute for Medieval Research (IMAFO), Cluster of Excellence "EurAsian Transformations".

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
