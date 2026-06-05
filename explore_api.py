import sys 
import json
import urllib.request
import urllib.parse
from collections import defaultdict

def run_pipeline(user_query: str) -> str:
    """
    this will run the entire deterministic pipeline:
    1. route natural language to find the keyword via gemini/openAI LLM.
    2. will fetch raw data securely from ClinicalTrials.gov V2 API.
    3. tally counts natively using python.
    4. Formats data into the required JSON visualization specification
    """
    print({user_query})
    try:
        search_term = route_query(user_query)
        print(f"[Success] LLM parsed search term: '{search_term}'\n")
    except Exception as e:
        print(f"[Failure] Routing failed: {e}", file=sys.stderr)
        sys.exit(1)
        
    print(f"[Fetching] Querying ClinicalTrials.gov API for '{search_term}'...") #now we fetch raw data from api.
    studies = fetch_studies(search_term)
    print(f"[Success] Retrieved {len(studies)} raw trials.\n")
    
    phase_counts = count_phases(studies)
    
    #Convert phase distribution dictionary into structured rows for the visual chart
    chart_data = [
        {"phase": phase, "trial_count": count} 
        for phase, count in sorted(phase_counts.items())
    ]
    
    #Now we construct the required visual specification schema
    viz_specification = {
        "visualization": {
            "type": "bar_chart",
            "title": f"Distribution of Clinical Trials for {search_term.capitalize()}",
            "encoding": {
                "x": {
                    "field": "phase",
                    "type": "nominal"
                },
                "y": {
                    "field": "trial_count",
                    "type": "quantitative"
                }
            },
            "data": chart_data,
            "meta": {
                "user_prompt": user_query,
                "resolved_keyword": search_term,
                "total_records_analyzed": len(studies),
                "data_source": "ClinicalTrials.gov API V2"
            }
        }
    }
    
    return json.dumps(viz_specification, indent=2)

def main():
    default_query = "Show me a chart displaying the phases of pneumonia trials"
    user_query = sys.argv[1] if len(sys.argv) > 1 else default_query
    
    try:
        output_json = run_pipeline(user_query)
        print(output_json)
    except KeyboardInterrupt:
        print("\n operation cancelled by user")
    except Exception as e:
        print(f"\n[Error] Pipeline failure : {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
