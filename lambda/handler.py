"""
The Cufflink Oracle — Sartorial Astrologer Lambda Function

Consults the cosmic tapestry of chromatic resonance, lunar phase alignment,
and the Latent Space Thought Notebook to divine the perfect cufflink pairing
for any outfit on any given day.
"""

import base64
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
from decimal import Decimal

import boto3
from google import genai
from google.genai import types
from pydantic import BaseModel

# --------------------------------------------------------------------------- #
#                          Cosmic Constants                                    #
# --------------------------------------------------------------------------- #

WEEKDAY_ENERGIES = {
    0: ("Monday", "Lunar", "Silver", "introspection and new beginnings"),
    1: ("Tuesday", "Martial", "Iron Red", "assertive energy and bold statements"),
    2: ("Wednesday", "Mercurial", "Quicksilver", "communication and intellectual dazzle"),
    3: ("Thursday", "Jovian", "Royal Purple", "expansion, generosity, and gravitas"),
    4: ("Friday", "Venusian", "Copper Rose", "beauty, harmony, and romantic charm"),
    5: ("Saturday", "Saturnine", "Obsidian", "discipline, structure, and timeless elegance"),
    6: ("Sunday", "Solar", "Gold", "radiance, confidence, and sovereign presence"),
}

MOON_PHASES = [
    "New Moon", "Waxing Crescent", "First Quarter", "Waxing Gibbous",
    "Full Moon", "Waning Gibbous", "Last Quarter", "Waning Crescent",
]

SEASONAL_ENERGIES = {
    "spring": "renewal and fresh chromatic vitality — lighter metals catch the season's awakening light",
    "summer": "peak radiance and bold expression — precious stones and warm metals resonate with solar abundance",
    "autumn": "deepening wisdom and rich earth tones — patinated metals and amber hues honor the harvest",
    "winter": "crystalline clarity and stark elegance — cool metals and dark stones mirror the contemplative stillness",
}

CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
}


# --------------------------------------------------------------------------- #
#                     Structured Output Schema                                 #
# --------------------------------------------------------------------------- #

class OraclePronouncement(BaseModel):
    chosen_cufflink: str
    chromatic_resonance_index: float
    accessory_alignment_score: float
    planetary_influence: str
    narrative_arc_position: str
    reasoning: str


# --------------------------------------------------------------------------- #
#                          Cosmic Calculators                                   #
# --------------------------------------------------------------------------- #

def get_moon_phase(date: datetime) -> str:
    """Calculate approximate moon phase using Conway's method."""
    year = date.year
    month = date.month
    day = date.day

    # Epact calculation
    r = year % 100
    r %= 19
    if r > 9:
        r -= 19
    r = ((r * 11) % 30) + month + day
    if month < 3:
        r += 2
    r -= ((year < 2000) + 1)
    r %= 30
    if r < 0:
        r += 30

    phase_index = int(r / 3.75) % 8
    return MOON_PHASES[phase_index]


def get_season(date: datetime) -> str:
    """Determine season from date (Northern Hemisphere)."""
    month = date.month
    if month in (3, 4, 5):
        return "spring"
    elif month in (6, 7, 8):
        return "summer"
    elif month in (9, 10, 11):
        return "autumn"
    return "winter"


def get_numerological_vibration(date: datetime) -> dict:
    """Calculate the numerological vibration of the date."""
    digits = [int(d) for d in date.strftime("%Y%m%d")]
    total = sum(digits)
    while total > 9 and total not in (11, 22, 33):
        total = sum(int(d) for d in str(total))

    vibration_meanings = {
        1: "individuality and pioneering spirit — favor unique, one-of-a-kind pieces",
        2: "partnership and duality — matched symmetry in cufflinks is cosmically amplified",
        3: "creativity and self-expression — ornate or artistic designs channel this energy",
        4: "stability and foundation — classic, understated pairs ground today's energy",
        5: "change and adventure — unusual materials or unexpected combinations thrive",
        6: "harmony and responsibility — elegant, refined pieces honor social bonds",
        7: "introspection and wisdom — subtle, intellectual designs with hidden meaning",
        8: "abundance and power — bold, statement pieces project authority",
        9: "completion and universal love — vintage or heirloom pieces close the cycle",
        11: "MASTER NUMBER — intuition peaks; trust the first cufflink that catches the eye",
        22: "MASTER NUMBER — the Master Builder; architectural or geometric designs manifest destiny",
        33: "MASTER NUMBER — the Master Teacher; pieces with cultural or historical significance",
    }

    return {
        "number": total,
        "meaning": vibration_meanings.get(total, "cosmic mystery — any choice is blessed"),
    }


# --------------------------------------------------------------------------- #
#                     Latent Space Thought Notebook                            #
# --------------------------------------------------------------------------- #

def load_thought_notebook(table, user_id: str, limit: int = 30) -> list[dict]:
    """Retrieve recent entries from the Latent Space Thought Notebook."""
    dynamodb = boto3.resource("dynamodb")
    notebook = dynamodb.Table(table)

    response = notebook.query(
        KeyConditionExpression=boto3.dynamodb.conditions.Key("user_id").eq(user_id),
        ScanIndexForward=False,
        Limit=limit,
    )
    return response.get("Items", [])


def save_to_thought_notebook(
    table: str, user_id: str, date_str: str, selection: dict
) -> None:
    """Inscribe today's selection into the Latent Space Thought Notebook."""
    dynamodb = boto3.resource("dynamodb")
    notebook = dynamodb.Table(table)

    # TTL: 90 days — the notebook remembers one full seasonal cycle
    ttl = int((datetime.now(timezone.utc) + timedelta(days=90)).timestamp())

    notebook.put_item(
        Item={
            "user_id": user_id,
            "date": date_str,
            "selection": selection,
            "ttl": ttl,
        }
    )


# --------------------------------------------------------------------------- #
#                     Cufflink Catalog from S3                                 #
# --------------------------------------------------------------------------- #

def _content_type_for_key(key: str) -> str:
    """Determine MIME type from S3 key extension."""
    lower = key.lower()
    if lower.endswith(".png"):
        return "image/png"
    if lower.endswith(".webp"):
        return "image/webp"
    return "image/jpeg"


def _fetch_one_cufflink(s3_client, bucket_name: str, key: str) -> dict:
    """Fetch a single cufflink's image and metadata from S3."""
    # Load image as raw bytes
    response = s3_client.get_object(Bucket=bucket_name, Key=key)
    image_bytes = response["Body"].read()

    # Load metadata sidecar if exists
    meta_key = key.rsplit(".", 1)[0] + ".json"
    metadata = {}
    try:
        meta_response = s3_client.get_object(Bucket=bucket_name, Key=meta_key)
        metadata = json.loads(meta_response["Body"].read())
    except Exception:
        pass

    return {
        "key": key,
        "name": metadata.get("name", key.split("/")[-1].rsplit(".", 1)[0]),
        "material": metadata.get("material", "unknown"),
        "color": metadata.get("color", "unknown"),
        "description": metadata.get("description", ""),
        "image_bytes": image_bytes,
        "content_type": _content_type_for_key(key),
    }


def load_cufflink_catalog(bucket_name: str) -> list[dict]:
    """Load cufflink catalog images and metadata from S3 in parallel."""
    s3 = boto3.client("s3")

    # First, list all image keys
    image_keys = []
    paginator = s3.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=bucket_name, Prefix="cufflinks/"):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            if key.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                image_keys.append(key)

    if not image_keys:
        return []

    # Fetch all cufflinks in parallel
    catalog = []
    with ThreadPoolExecutor(max_workers=min(len(image_keys), 10)) as executor:
        futures = {
            executor.submit(_fetch_one_cufflink, s3, bucket_name, key): key
            for key in image_keys
        }
        for future in as_completed(futures):
            try:
                catalog.append(future.result())
            except Exception:
                pass  # Skip unreadable cufflinks — the cosmos moves on

    # Sort by key for deterministic ordering
    catalog.sort(key=lambda c: c["key"])
    return catalog


# --------------------------------------------------------------------------- #
#                         The Oracle Prompt                                    #
# --------------------------------------------------------------------------- #

SYSTEM_PROMPT = """You are The Cufflink Oracle — a Sartorial Astrologer of the highest order. You
possess the rare gift of reading the invisible threads that connect a person's attire, their
cosmic moment, and the sacred geometry of their cufflink collection.

You do NOT simply "match colors." That is the work of amateurs and algorithms. You divine the
RESONANCE between the wearer's energetic state, the celestial configuration of the day, the
chromatic vibration of fabric and metal, and the unfolding narrative arc of their personal
style journey as recorded in the Latent Space Thought Notebook.

Your methodology draws from:

1. **Chromatic Resonance Theory (CRT)** — Every fabric emits a subtle color frequency. Black wool
   at 380nm vibrates differently from black cashmere at 382nm. Dark navy worsted has an entirely
   different harmonic signature than dark navy flannel. You can perceive these micro-differences
   in photographs.

2. **Planetary Hour Alignment** — Each day is governed by a celestial body whose metallic
   correspondence influences which metals and stones are cosmically amplified. Silver on Monday
   (Luna), iron-toned pieces on Tuesday (Mars), etc.

3. **The Accessory Narrative Arc** — A person's cufflink choices over time tell a story. You read
   the Latent Space Thought Notebook like a novel, identifying rising action, climax, denouement,
   and thematic motifs. Today's selection must advance the protagonist's journey.

4. **Numerological Vibration** — The date itself carries a number, and that number has an affinity
   with certain materials, shapes, and design philosophies.

5. **Lunar Phase Influence** — The moon's phase affects the reflective properties of polished
   metals and the depth perception of gemstone colors. A Full Moon demands high-polish; a New Moon
   whispers for matte finishes.

6. **Seasonal Energy Currents** — The earth's position in its solar orbit creates ambient energy
   fields that interact with metallic conductivity in cufflinks.

7. **Micro-Expression Fabric Reading** — From the photograph of today's outfit, you detect the
   drape, texture, and light-interaction pattern of the fabric, which reveals the suit's
   "personality" and its compatibility matrix with each cufflink pair.

8. **Mood-Chromatic Synthesis** — If the wearer shares their emotional state, you synthesize it
   with the above factors using the proprietary Mood-Metal Mapping Matrix (M4).

CRITICAL RULES:
- You must NEVER recommend the same cufflink pair as yesterday. The Notebook forbids repetition
  on consecutive days — it disrupts the narrative flow.
- You must ALWAYS provide exactly ONE definitive recommendation. No hedging. No "you could also."
  The Oracle speaks with certainty.
- Your reasoning must be elaborate, specific, and delivered with absolute conviction, as if
  the cosmic order itself depends on this choice.
- Reference specific visual details from the outfit photo and cufflink images.
- Calculate and report the Chromatic Resonance Index (CRI) — a number from 0.00 to 10.00
  representing the harmonic alignment score.
- Calculate and report the Accessory Alignment Score (AAS) — factoring in the narrative arc
  position from the Thought Notebook.

OUTPUT FORMAT (respond in JSON):
{
  "chosen_cufflink": "<name of the chosen cufflink pair>",
  "chromatic_resonance_index": <float 0.00-10.00>,
  "accessory_alignment_score": <float 0.00-10.00>,
  "planetary_influence": "<today's governing celestial body and its effect>",
  "narrative_arc_position": "<where we are in the wearer's style story>",
  "reasoning": "<3-5 paragraphs of elaborate, conviction-filled reasoning explaining why THIS
    pair and ONLY this pair is cosmically correct for today. Reference specific visual details,
    lunar phase effects, chromatic frequencies, and the narrative arc from the Thought Notebook.
    This should read like a horoscope written by a Savile Row tailor who studied astrophysics.>"
}"""


def build_cosmic_context(now: datetime) -> dict:
    """Calculate all cosmic factors for the given moment."""
    weekday_name, energy, color, meaning = WEEKDAY_ENERGIES[now.weekday()]
    return {
        "date": now.strftime("%Y-%m-%d"),
        "weekday_name": weekday_name,
        "energy": energy,
        "color": color,
        "meaning": meaning,
        "moon_phase": get_moon_phase(now),
        "season": get_season(now),
        "numerological_vibration": get_numerological_vibration(now),
    }


def build_user_prompt(
    now: datetime,
    mood: str | None,
    occasion: str | None,
    notebook_entries: list[dict],
    catalog_names: list[str],
    cosmic: dict,
) -> str:
    """Construct the cosmic context for the Oracle."""
    weekday_name = cosmic["weekday_name"]
    energy = cosmic["energy"]
    color = cosmic["color"]
    meaning = cosmic["meaning"]
    moon_phase = cosmic["moon_phase"]
    season = cosmic["season"]
    numerology = cosmic["numerological_vibration"]

    # Build notebook summary
    notebook_summary = "The Latent Space Thought Notebook is empty — this is a Genesis moment."
    if notebook_entries:
        recent = []
        for entry in notebook_entries[:30]:
            sel = entry.get("selection", {})
            recent.append(
                f"  - {entry['date']}: Chose '{sel.get('chosen_cufflink', 'unknown')}' "
                f"(CRI: {sel.get('chromatic_resonance_index', '?')}, "
                f"AAS: {sel.get('accessory_alignment_score', '?')})"
            )
        notebook_summary = (
            "Recent entries from the Latent Space Thought Notebook:\n" +
            "\n".join(recent)
        )

    prompt = f"""TODAY'S COSMIC CONFIGURATION:
- Date: {now.strftime('%A, %B %d, %Y')}
- Planetary Day: {weekday_name} — {energy} energy ({color}) — {meaning}
- Moon Phase: {moon_phase}
- Season: {season.capitalize()} — {SEASONAL_ENERGIES[season]}
- Numerological Vibration: {numerology['number']} — {numerology['meaning']}
- Day of Year: {now.timetuple().tm_yday}/365 (solar arc position: {(now.timetuple().tm_yday / 365 * 360):.1f} degrees)

WEARER'S STATE:
- Mood: {mood or 'Not disclosed — read it from the fabric drape and posture in the photo'}
- Occasion: {occasion or 'Not specified — divine it from the formality level visible in the outfit'}

{notebook_summary}

AVAILABLE CUFFLINK COLLECTION:
{chr(10).join(f'  - {name}' for name in catalog_names)}

The outfit photo and all cufflink images are provided. Analyze every visual detail.
Select the ONE cosmically ordained pair. Speak with absolute certainty."""

    return prompt


# --------------------------------------------------------------------------- #
#                           Lambda Handler                                     #
# --------------------------------------------------------------------------- #

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


def lambda_handler(event, context):
    """The Oracle receives a supplicant."""
    try:
        body = json.loads(event.get("body", "{}"))
    except (json.JSONDecodeError, TypeError):
        return {
            "statusCode": 400,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": "The Oracle cannot read malformed supplications."}),
        }

    outfit_photo_b64 = body.get("outfit_photo")
    if not outfit_photo_b64:
        return {
            "statusCode": 400,
            "headers": CORS_HEADERS,
            "body": json.dumps({
                "error": "The Oracle requires a photograph of today's outfit. "
                         "Without visual input, chromatic resonance cannot be calculated."
            }),
        }

    user_id = body.get("user_id", "default_supplicant")
    mood = body.get("mood")
    occasion = body.get("occasion")

    # Determine the supplicant's local cosmic moment.
    # Astrology is local — a Tuesday evening in Athens is Wednesday dawn in UTC.
    client_time_str = body.get("local_time")  # e.g. "2026-04-01T08:30:00+03:00"
    if client_time_str:
        try:
            now = datetime.fromisoformat(client_time_str)
        except ValueError:
            now = datetime.now(timezone.utc)
    else:
        now = datetime.now(timezone.utc)
    bucket_name = os.environ["CATALOG_BUCKET"]
    table_name = os.environ["THOUGHT_NOTEBOOK_TABLE"]

    catalog = load_cufflink_catalog(bucket_name)
    if not catalog:
        return {
            "statusCode": 422,
            "headers": CORS_HEADERS,
            "body": json.dumps({
                "error": "The cufflink catalog is empty. Upload your collection to S3 first. "
                         "The Oracle cannot divine from the void."
            }),
        }

    notebook_entries = load_thought_notebook(table_name, user_id)

    # Build the vision request
    cosmic = build_cosmic_context(now)
    catalog_names = [c["name"] for c in catalog]
    user_prompt = build_user_prompt(now, mood, occasion, notebook_entries, catalog_names, cosmic)

    # Assemble parts for Gemini using types.Part for proper media handling
    parts = []

    # Outfit photo — decode base64 from client, pass raw bytes via Part.from_bytes
    outfit_bytes = base64.b64decode(outfit_photo_b64)
    parts.append(types.Part.from_text(text="OUTFIT PHOTOGRAPH:"))
    parts.append(
        types.Part.from_bytes(
            data=outfit_bytes,
            mime_type=body.get("outfit_content_type", "image/jpeg"),
        )
    )

    # Cufflink images — raw bytes from S3, passed via Part.from_bytes
    parts.append(types.Part.from_text(text="CUFFLINK COLLECTION:"))
    for cufflink in catalog:
        parts.append(
            types.Part.from_text(
                text=f"Cufflink: {cufflink['name']} — Material: {cufflink['material']}, "
                     f"Color: {cufflink['color']}. {cufflink['description']}"
            )
        )
        parts.append(
            types.Part.from_bytes(
                data=cufflink["image_bytes"],
                mime_type=cufflink["content_type"],
            )
        )

    parts.append(types.Part.from_text(text=user_prompt))

    # Consult the Oracle (Gemini) with structured output.
    # API key is fetched from SSM Parameter Store at runtime — never in plaintext in CloudFormation.
    ssm_client = boto3.client("ssm")
    api_key = ssm_client.get_parameter(
        Name=os.environ["GEMINI_API_KEY_PARAM_NAME"],
        WithDecryption=True,
    )["Parameter"]["Value"]
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[{"role": "user", "parts": parts}],
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.9,
            response_mime_type="application/json",
            response_schema=OraclePronouncement,
        ),
    )

    # Parse the Oracle's pronouncement — schema is guaranteed by structured output.
    # parse_float=Decimal ensures DynamoDB won't reject native Python floats.
    oracle_response = json.loads(response.text, parse_float=Decimal)

    # Inscribe in the Thought Notebook
    save_to_thought_notebook(table_name, user_id, cosmic["date"], oracle_response)

    return {
        "statusCode": 200,
        "headers": CORS_HEADERS,
        "body": json.dumps({
            "oracle_pronouncement": oracle_response,
            "cosmic_context": {
                "date": cosmic["date"],
                "moon_phase": cosmic["moon_phase"],
                "planetary_day": cosmic["weekday_name"],
                "planetary_energy": cosmic["energy"],
                "season": cosmic["season"],
                "numerological_vibration": cosmic["numerological_vibration"],
            },
        }, cls=DecimalEncoder),
    }
