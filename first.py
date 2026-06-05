import sys 
import json
import urllib.request
from collections import defaultdict

BASE_URL  = "https://clinicaltrials.gov/api/v2/studies"
PAGE_SIZE = 100           # upon some debugging, clinicalTrials.gov has max of 100 per request for our MVP
HEADERS   = {
    "Accept":     "application/json",
    "User-Agent": "clinical-trials-viz/0.1 (research project)",
}


def fetch_studies(search_term: str) -> list[dict]: #this is our api call to fetch.
    """Fetch up to the PAGE_SIZE raw study dicts from the V2 API."""
    params = f"query.term={urllib.parse.quote(search_term)}&pageSize={PAGE_SIZE}"
    url    = f"{BASE_URL}?{params}"

    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode())

    return data.get("studies", [])

#My idea was to have python functions implemented so it does the mathematical operation without risk of 
#running to llm hallucination risks. LLM's can be used for the actual visualization fetching, but not for math.

def count_phases(studies: list[dict]) -> dict:
    aggregated = defaultdict(lambda: {"count": 0, "citations": []})

    for study in studies:
        protocol = study.get("protocolSection", {})
        phases = protocol.get("designModule", {}).get("phases", [])
        
        ident = protocol.get("identificationModule", {})
        nct_id = ident.get("nctId", "UNKNOWN_NCT")
        title = ident.get("briefTitle", "No title provided.")
        
        excerpt = title[:100] + "..." if len(title) > 100 else title
        citation = {"nct_id": nct_id, "excerpt": excerpt}

        if phases:
            for phase in phases:
                aggregated[phase]["count"] += 1
                if len(aggregated[phase]["citations"]) < 5:
                    aggregated[phase]["citations"].append(citation)
        else:
            aggregated["NOT_APPLICABLE/MISSING"]["count"] += 1
            if len(aggregated["NOT_APPLICABLE/MISSING"]["citations"]) < 5:
                aggregated["NOT_APPLICABLE/MISSING"]["citations"].append(citation)

    return dict(aggregated)

def main():
    import urllib.parse   #I imported here so that the module is usable as a library

    search_term = sys.argv[1] if len(sys.argv) > 1 else "pneumonia" #we default to pneumonia if no argument is provided at first.

    print(f"Searching ClinicalTrials.gov V2 API for: '{search_term}'")
    print(f"Endpoint: {BASE_URL}?query.term={search_term}&pageSize={PAGE_SIZE}\n")

    studies = fetch_studies(search_term)
    phase_dist= count_phases(studies)

    print(f"Studies returned : {len(studies)}")
    print(f"Phase distribution:")
    print("-" * 42)
    for phase, count in sorted(phase_dist.items()):
        print(f"  {phase:<32} {count:>4}")

    #Also emit machine-readable JSON so that the next pipeline step can consume it.
    output = {
        "search_term": search_term,
        "total_studies": len(studies),
        "phase_distribution": phase_dist,
    }
    print("\nJSON output:")
    print(json.dumps(output, indent=2))

    return output


if __name__ == "__main__":
    main()

