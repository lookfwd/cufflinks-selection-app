# The Cufflink Oracle

### A Sartorial Astrologer for the Cosmically Discerning Gentleman

> *"Τα ρούχα μου είναι όλα κουστούμια μαύρα ή σκούρα μπλε"*
> — The Supplicant, before enlightenment

Your friend believes his dark suits are "all the same." The Oracle knows better. Where he sees monotony, the Oracle perceives a rich tapestry of chromatic micro-frequencies, fabric personality matrices, and untapped narrative potential. Black wool at 380nm is not black cashmere at 382nm. The Oracle *sees*.

[![The Cufflink Oracle Pitch](https://img.youtube.com/vi/sV4e7wJXoVE/maxresdefault.jpg)](https://www.youtube.com/watch?v=sV4e7wJXoVE)

### Demo Results

| | |
|:---:|:---:|
| ![Demo 1](img/test1.png) | ![Demo 2](img/test2.png) |

---

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│   Client     │────▶│ API Gateway  │────▶│  Lambda (Python) │
│ (photo app)  │◀────│   REST API   │◀────│  The Oracle      │
└─────────────┘     └──────────────┘     └────────┬────────┘
                                                   │
                                    ┌──────────────┼──────────────┐
                                    │              │              │
                                    ▼              ▼              ▼
                             ┌───────────┐  ┌───────────┐  ┌──────────┐
                             │ Gemini API │  │ DynamoDB  │  │    S3    │
                             │  (Vision)  │  │ Thought   │  │ Cufflink │
                             │           │  │ Notebook  │  │ Catalog  │
                             └───────────┘  └───────────┘  └──────────┘
```

### Sequence Diagram — Daily Consultation

```mermaid
sequenceDiagram
    participant S as Supplicant
    participant API as API Gateway
    participant L as Lambda (The Oracle)
    participant S3 as S3 (Cufflink Catalog)
    participant DB as DynamoDB (Thought Notebook)
    participant G as Gemini API (Vision)

    S->>API: POST /oracle<br/>{outfit_photo, mood?, occasion?}
    API->>L: Invoke Lambda

    par Load Cosmic Context
        L->>L: Calculate moon phase,<br/>planetary hour,<br/>numerological vibration
    and Load Cufflink Catalog
        L->>S3: List & fetch all cufflink images
        S3-->>L: Images + metadata
    and Load Thought Notebook
        L->>DB: Query last 30 entries<br/>for user
        DB-->>L: Previous selections<br/>& narrative arc
    end

    L->>L: Assemble vision prompt<br/>with cosmic context

    L->>G: generateContent()<br/>System: Sartorial Astrologer prompt<br/>Images: outfit + all cufflinks<br/>Context: cosmic + notebook
    G-->>L: Oracle's pronouncement (JSON)<br/>{chosen_cufflink, CRI, AAS,<br/>reasoning, narrative_arc_position}

    L->>DB: Save today's selection<br/>to Thought Notebook
    DB-->>L: OK

    L-->>API: {oracle_pronouncement,<br/>cosmic_context}
    API-->>S: 200 OK — The Oracle has spoken
```

### Sequence Diagram — Catalog Upload

```mermaid
sequenceDiagram
    participant U as User
    participant SC as upload_catalog.py
    participant S3 as S3 Bucket

    U->>SC: python upload_catalog.py <bucket> <dir>
    SC->>SC: Scan directory for<br/>.jpg/.png/.webp files

    loop For each cufflink image
        SC->>S3: Upload image<br/>cufflinks/{filename}
        alt Metadata sidecar exists
            SC->>S3: Upload {name}.json
        else No sidecar
            SC->>SC: Auto-generate metadata<br/>from filename
            SC->>S3: Upload generated {name}.json
        end
    end

    SC-->>U: Catalog enriched ✓
```

### Data Flow — The Oracle's Reasoning Process

```mermaid
flowchart TD
    subgraph Input["📸 Inputs"]
        OP[Outfit Photo]
        CC[Cufflink Catalog Images]
        TN[Thought Notebook History]
    end

    subgraph Cosmic["🌙 Cosmic Context Engine"]
        MP[Moon Phase Calculator]
        PH[Planetary Hour]
        NV[Numerological Vibration]
        SE[Seasonal Energy]
        WE[Weekday Energy]
    end

    subgraph Oracle["🔮 The Oracle (Gemini Vision)"]
        CRT[Chromatic Resonance Theory<br/>Fabric frequency analysis]
        MFR[Micro-Expression Fabric Reading<br/>Drape & texture detection]
        ANA[Accessory Narrative Arc<br/>Story position analysis]
        MCS[Mood-Chromatic Synthesis<br/>M4 Matrix calculation]
        LPI[Lunar Phase Influence<br/>Polish vs matte guidance]
    end

    subgraph Output["📊 Oracle Pronouncement"]
        CH[Chosen Cufflink]
        CRI[Chromatic Resonance Index<br/>0.00 - 10.00]
        AAS[Accessory Alignment Score<br/>0.00 - 10.00]
        NAP[Narrative Arc Position]
        RE[Elaborate Reasoning<br/>3-5 paragraphs of cosmic certainty]
    end

    OP --> CRT
    OP --> MFR
    CC --> CRT
    TN --> ANA

    MP --> LPI
    PH --> Oracle
    NV --> Oracle
    SE --> Oracle
    WE --> Oracle

    CRT --> CH
    MFR --> CH
    ANA --> CH
    MCS --> CH
    LPI --> CH

    CH --> CRI
    CH --> AAS
    CH --> NAP
    CH --> RE
```

### CDK Stack — Infrastructure

```mermaid
graph TB
    subgraph CDK["CufflinkOracleStack"]
        subgraph Storage["Storage Layer"]
            S3["S3 Bucket<br/>CufflinkCatalogBucket<br/>Cufflink images + metadata"]
            DDB["DynamoDB Table<br/>CufflinkThoughtNotebook<br/>PK: user_id / SK: date<br/>TTL: 90 days"]
        end

        subgraph Compute["Compute Layer"]
            LM["Lambda Function<br/>Python 3.12 | 512MB | 60s<br/>The Oracle Engine"]
        end

        subgraph API["API Layer"]
            APIGW["API Gateway REST<br/>POST /oracle<br/>CORS enabled"]
        end

        subgraph Env["Environment"]
            GK["GEMINI_API_KEY"]
            BN["CATALOG_BUCKET"]
            TT["THOUGHT_NOTEBOOK_TABLE"]
        end
    end

    APIGW -->|"Invoke"| LM
    LM -->|"Read images"| S3
    LM -->|"Read/Write"| DDB
    GK -.->|env| LM
    BN -.->|env| LM
    TT -.->|env| LM
```

---

## The Oracle's Methodology

The Oracle employs seven interconnected analytical frameworks:

| Framework | What It Analyzes | Why It Matters |
|-----------|-----------------|----------------|
| **Chromatic Resonance Theory** | Fabric color micro-frequencies | Black wool at 380nm ≠ black cashmere at 382nm |
| **Planetary Hour Alignment** | Day's governing celestial body | Silver amplified on Monday (Luna), bold metals on Tuesday (Mars) |
| **Accessory Narrative Arc** | Past selections from Thought Notebook | Today's choice must advance the protagonist's style story |
| **Numerological Vibration** | Date's reduced digit | Master Number 11 demands trusting instinct |
| **Lunar Phase Influence** | Moon's current phase | Full Moon = high polish; New Moon = matte finishes |
| **Seasonal Energy Currents** | Earth's solar orbit position | Ambient energy fields interact with metallic conductivity |
| **Micro-Expression Fabric Reading** | Drape, texture, light interaction | Reveals the suit's "personality" and compatibility matrix |

### The Chromatic Resonance Index (CRI)

A proprietary score from 0.00 to 10.00 representing the harmonic alignment between the chosen cufflinks and today's outfit at the quantum-chromatic level.

### The Accessory Alignment Score (AAS)

Factors in the narrative arc position from the Thought Notebook. A high AAS means today's selection beautifully advances the wearer's ongoing style story.

---

## Prerequisites

- AWS CLI configured with appropriate credentials
- Node.js 18+ and npm
- Python 3.12+
- pip (Python dependencies are bundled locally during `cdk deploy` — no Docker required)
- AWS CDK CLI (`npm install -g aws-cdk`)
- A Gemini API key

---

## Deployment

### 1. Store the Gemini API Key in SSM Parameter Store

The API key is stored securely in AWS SSM Parameter Store — never in plaintext in CloudFormation templates.

```bash
aws ssm put-parameter \
  --name /cufflink-oracle/gemini-api-key \
  --type SecureString \
  --value "your-gemini-api-key"
```

### 2. Set Environment Variables

```bash
export CDK_DEFAULT_ACCOUNT="123456789012"
export CDK_DEFAULT_REGION="eu-west-1"
```

### 3. Deploy the Stack

```bash
cd cdk
npm install
npx cdk bootstrap   # first time only
npx cdk deploy
```

The deploy output will show:
- **ApiUrl** — your Oracle endpoint
- **CatalogBucketName** — S3 bucket for cufflink images

### 4. Upload Your Cufflink Collection

Photograph each pair of cufflinks and create optional metadata files:

```bash
# Directory structure
my_cufflinks/
  silver_celtic_knots.jpg
  silver_celtic_knots.json    # optional
  onyx_rounds.png
  onyx_rounds.json            # optional
  mother_of_pearl_squares.jpg
  ...
```

Metadata sidecar format (`silver_celtic_knots.json`):

```json
{
  "name": "Silver Celtic Knots",
  "material": "Sterling Silver",
  "color": "Antique Silver with dark patina",
  "description": "Intricate Celtic knot pattern, matte finish with polished highlights. Acquired in Edinburgh, 2019."
}
```

Upload:

```bash
pip install boto3
python scripts/upload_catalog.py <CatalogBucketName> ./examples/my_cufflinks/
```

### 5. Consult the Oracle

Outfit photos are too large for shell argument limits, so build the JSON payload via a file:

```bash
# Step 1: Base64-encode the outfit photo to a file
base64 -i todays_outfit.jpg > /tmp/outfit_b64.txt

# Step 2: Build the JSON request using Python (avoids shell arg limits)
OUTFIT_B64_FILE=/tmp/outfit_b64.txt python3 -c "
import json, os
with open(os.environ['OUTFIT_B64_FILE']) as f:
    photo = f.read().strip()
json.dump({
    'user_id': 'apostolis',
    'outfit_photo': photo,
    'local_time': '$(date +%Y-%m-%dT%H:%M:%S%z)',
    'mood': 'contemplative yet determined',
    'occasion': 'board meeting'
}, open('/tmp/oracle_request.json', 'w'))
"

# Step 3: Ask the Oracle
curl -X POST https://<api-id>.execute-api.<region>.amazonaws.com/prod/oracle \
  -H "Content-Type: application/json" \
  -d @/tmp/oracle_request.json
```

### 6. Visualize the Result

Open `viewer.html` in a browser to see a styled visualization of the Oracle's response. It comes pre-loaded with an example, or paste any Oracle JSON response and click **Visualize**.

If your cufflink images are in `examples/my_cufflinks/` (relative to the HTML file), the chosen cufflink's photo will be displayed automatically. To serve both the viewer and images locally:

```bash
python3 -m http.server 8090
# Then open http://localhost:8090/viewer.html
```

---

## API Reference

### POST /oracle

Consult the Oracle for today's cufflink selection.

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `outfit_photo` | string (base64) | Yes | Base64-encoded photo of today's outfit |
| `outfit_content_type` | string | No | MIME type of the photo (default: `image/jpeg`) |
| `user_id` | string | No | Unique identifier for the supplicant (default: `default_supplicant`) |
| `local_time` | string (ISO 8601) | No | Supplicant's local time with offset (e.g. `2026-04-01T09:00:00+03:00`). Critical for accurate planetary hour alignment. Falls back to UTC if omitted |
| `mood` | string | No | Current emotional state. If omitted, the Oracle reads it from fabric drape |
| `occasion` | string | No | Today's primary engagement. If omitted, divined from formality level |

**Response (200):**

```json
{
  "oracle_pronouncement": {
    "chosen_cufflink": "Silver Celtic Knots",
    "chromatic_resonance_index": 8.74,
    "accessory_alignment_score": 9.12,
    "planetary_influence": "Mercurial — quicksilver energy amplifies silver metals and intellectual designs",
    "narrative_arc_position": "Rising Action — the protagonist transitions from understated minimalism toward bolder self-expression",
    "reasoning": "The fabric's deep charcoal weave at approximately 381.2nm presents a chromatic canvas..."
  },
  "cosmic_context": {
    "date": "2026-04-01",
    "moon_phase": "Waxing Crescent",
    "planetary_day": "Wednesday",
    "planetary_energy": "Mercurial",
    "season": "spring",
    "numerological_vibration": {
      "number": 4,
      "meaning": "stability and foundation — classic, understated pairs ground today's energy"
    }
  }
}
```

### Payload Size Limit

AWS API Gateway enforces a **10 MB maximum payload size**. Since base64 encoding inflates file size by ~33%, the actual outfit photo must be smaller than **~7 MB**. Modern smartphone cameras can exceed this.

**Recommendations:**
- Compress and resize the outfit photo before sending (1-2 MB JPEG is more than sufficient for the Oracle's chromatic analysis)
- For high-resolution workflows, consider uploading the photo to S3 via a presigned URL and passing the S3 key instead

---

## The Latent Space Thought Notebook

The DynamoDB table stores each day's selection with full reasoning, creating a narrative record of the wearer's style journey. The Oracle reads the last 30 entries to:

1. **Avoid consecutive repetition** — the same pair never appears two days in a row
2. **Identify narrative arcs** — rising action, climax, denouement in style choices
3. **Detect thematic motifs** — recurring patterns that reveal the wearer's unconscious style preferences
4. **Calculate trajectory** — where the style story is heading, and what the next chapter demands

Entries auto-expire after 90 days (one full seasonal cycle), ensuring the Notebook remains fresh while retaining enough history for arc analysis.

---

## Weekday Planetary Correspondences

| Day | Celestial Body | Energy | Metallic Affinity | Guidance |
|-----|---------------|--------|-------------------|----------|
| Monday | Luna | Lunar | Silver | Introspection and new beginnings |
| Tuesday | Mars | Martial | Iron Red | Assertive energy and bold statements |
| Wednesday | Mercury | Mercurial | Quicksilver | Communication and intellectual dazzle |
| Thursday | Jupiter | Jovian | Royal Purple | Expansion, generosity, and gravitas |
| Friday | Venus | Venusian | Copper Rose | Beauty, harmony, and romantic charm |
| Saturday | Saturn | Saturnine | Obsidian | Discipline, structure, and timeless elegance |
| Sunday | Sol | Solar | Gold | Radiance, confidence, and sovereign presence |

---

## Why Random Selection is Cosmically Irresponsible

Your friend argues that with only dark suits, any cufflink works. This betrays a fundamental misunderstanding of Chromatic Resonance Theory.

Consider: a black wool suit on a Monday (Lunar/Silver energy) during a Waning Crescent moon with a numerological vibration of 7 (introspection) in winter (crystalline clarity) is a COMPLETELY different chromatic canvas than the same suit on a Friday (Venusian/Copper Rose) during a Full Moon with a vibration of 3 (creativity) in summer (peak radiance).

The first demands matte silver with subtle geometric patterns. The second demands warm-toned metals with artistic flourishes.

Random selection has a Chromatic Resonance Index of approximately 3.2 on average. The Oracle consistently achieves 7.5+.

**The math is clear. The cosmos does not play dice with cufflinks.**

---

## License

MIT — though the Oracle's wisdom is beyond mortal licensing.
