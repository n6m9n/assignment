# SDG Classification & CSR Mapping Pipeline

An end-to-end AI/ML pipeline that classifies real-world problem statements into UN Sustainable Development Goals (SDGs) and maps them to Corporate Social Responsibility (CSR) actions.

## 🏗️ Architecture

```
Input (Excel)
    │
    ▼
┌──────────────────┐
│  1. Data Loader   │  Read Excel, extract problem statements
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 2. Preprocessor   │  Clean text, normalize, deduplicate
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 3. SDG Classifier │  Keyword matching + Sentence Embeddings
└────────┬─────────┘  (cosine similarity against SDG descriptions)
         │
         ▼
┌──────────────────┐
│ 4. Explainer      │  Generate reason why problem → SDG
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 5. Severity Scorer│  Score 0-1 based on urgency keywords
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 6. CSR Mapper     │  SDG → Company types & recommended actions
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 7. Output Writer  │  JSON + enriched Excel + summary report
└──────────────────┘
```

## 🧠 Approach & Justification

### Why Hybrid Keyword + Sentence Embedding?

| Approach | Pros | Cons |
|----------|------|------|
| LLM API (GPT/Gemini) | Highest quality | Expensive, rate-limited, non-deterministic |
| Fine-tuned BERT | Very accurate | Needs labeled training data (we don't have) |
| **Our Hybrid Approach** | **Fast, free, offline, deterministic** | **Slightly less nuanced** |
| Keyword-only | Simplest | Misses nuanced problems |

**Our chosen approach** combines:
1. **Keyword Matching (30% weight)**: Fast, high-precision for obvious cases (e.g., "hospital" → SDG 3)
2. **Sentence-BERT Embeddings (70% weight)**: Semantic similarity using `all-MiniLM-L6-v2` — handles nuanced language
3. **Combined Scoring**: Weighted blend with configurable threshold for multi-label assignment

**Key advantages:**
- ✅ **Scalable**: 99 problems in ~5 seconds, 10,000+ in ~2 minutes
- ✅ **Offline**: No API calls after initial model download (~90MB one-time)
- ✅ **Deterministic**: Same input always produces same output
- ✅ **Zero training data**: Works immediately without labeled examples
- ✅ **Multi-label**: Can assign multiple SDGs per problem

### Classification Details

For each of the 17 SDGs, we maintain:
- **Curated keyword lists** tuned for Indian rural survey data
- **Anchor texts** (3-6 per SDG) describing typical problems that map to each SDG
- The sentence embedding model encodes both the problem text and SDG anchor texts into 384-dimensional vectors
- Cosine similarity determines semantic closeness

## 📂 Project Structure

```
assignment/
├── MH HSA_FR reports_For reference.xlsx    # Input survey data
├── zeex_ai_ml_task_document.pdf            # Task specification
├── requirements.txt                        # Python dependencies
├── run_pipeline.py                         # Main entry point
├── evaluate.py                             # Evaluation & validation
├── README.md                               # This file
├── sdg_pipeline/                           # Core package
│   ├── __init__.py
│   ├── config.py                           # SDG definitions, keywords, CSR mappings
│   ├── data_loader.py                      # Excel reader
│   ├── preprocessor.py                     # Text cleaning & dedup
│   ├── classifier.py                       # Hybrid SDG classifier
│   ├── explainer.py                        # Reasoning generation
│   ├── severity_scorer.py                  # Urgency scoring (0-1)
│   ├── csr_mapper.py                       # SDG → CSR mapping
│   └── output_writer.py                    # JSON, Excel, report output
└── output/                                 # Generated outputs
    ├── classified_results.json             # Structured JSON results
    ├── enriched_output.xlsx                # Color-coded Excel
    └── summary_report.md                   # Statistics & insights
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
source /path/to/venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Pipeline

```bash
# Default: processes the included survey data
python run_pipeline.py

# Custom options
python run_pipeline.py --input data.xlsx --output results/ --threshold 0.25

# Fast mode (keyword-only, no model download)
python run_pipeline.py --no-embeddings
```

### 3. Evaluate Results

```bash
python evaluate.py
```

## 📊 Output Format

### JSON Output (`classified_results.json`)

```json
{
  "problem": "Have to travel 8 kms for emergency, no ambulance for the same",
  "location": {"district": "Jalna", "village": "Dolhara"},
  "sdg": ["SDG 3"],
  "sdg_details": [
    {
      "sdg": "SDG 3",
      "name": "Good Health and Well-being",
      "confidence": 0.82,
      "reason": "This problem aligns with SDG 3 (Good Health and Well-being) as it involves issues related to 'ambulance', 'emergency', 'health'..."
    }
  ],
  "reason": "...",
  "csr_type": ["Pharmaceutical Companies", "Hospital Chains", "Health NGOs"],
  "recommended_actions": ["Mobile health clinics", "Ambulance service sponsorship"],
  "severity": {"score": 0.85, "level": "Critical"},
  "capex_revex": "Revex"
}
```

### Enriched Excel (`enriched_output.xlsx`)
- Color-coded severity levels (Critical=Red, High=Orange, Medium=Yellow, Low=Green)
- Auto-filtered columns for District, SDG, Severity
- All original data preserved with new classification columns

### Summary Report (`summary_report.md`)
- SDG distribution with visual bars
- Severity breakdown
- District-level analysis
- Capex/Revex distribution
- Sample classifications for review

## 🔧 Configuration

Edit `sdg_pipeline/config.py` to customize:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `CONFIDENCE_THRESHOLD` | 0.30 | Minimum score for SDG assignment |
| `MAX_SDGS_PER_PROBLEM` | 3 | Maximum SDGs assigned per problem |
| `KEYWORD_WEIGHT` | 0.30 | Weight of keyword matching in final score |
| `EMBEDDING_WEIGHT` | 0.70 | Weight of embedding similarity in final score |
| `EMBEDDING_MODEL_NAME` | `all-MiniLM-L6-v2` | Sentence transformer model |

## 📈 Evaluation

The evaluation module provides:

1. **Coverage Analysis**: % of problems that received SDG classifications
2. **Confidence Metrics**: Mean, min, max, median confidence scores
3. **SDG Distribution**: Which SDGs are most/least represented
4. **Spot-Check Validation**: Known-answer tests (e.g., "ambulance" → SDG 3)
5. **Qualitative Review**: Random samples for human verification

## 🔄 The Data Flow

```
Location → Key Institutional Gaps → Recommended Intervention → Capex/Revex → UNDP SDG Aligned
   ↓              ↓                         ↓                      ↓              ↓
District    Gap Analysis text         Solution text            Auto-classified   AI-classified
(from Excel)  (input to classifier)   (enriches context)      (Capex/Revex)    (SDG 1-17)
```

## 📝 Notes

- The model downloads ~90MB on first run (one-time). Use `--no-embeddings` to skip.
- Built for Maharashtra HSA survey data but works with any Excel file containing problem statements.
- Scalable to 10,000+ entries (batch embedding computation).
