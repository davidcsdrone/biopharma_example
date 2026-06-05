import sys
import json
from main import route_query
from first import fetch_studies, count_phases 
from dotenv import load_dotenv  

load_dotenv()

def run_pipeline(user_query: str) -> str:
    print(f"\n--- Processing: '{user_query}' ---")
    
    search_term = route_query(user_query)
    print({search_term})
        
    studies = fetch_studies(search_term)
    print({len(studies)})
    
    phase_data = count_phases(studies)
    
    PHASE_ORDER = ["EARLY_PHASE1", "PHASE1", "PHASE2", "PHASE3", "PHASE4", "NA", "NOT_APPLICABLE/MISSING"]
    
    sorted_phases = sorted(
        phase_data.items(), 
        key=lambda x: PHASE_ORDER.index(x[0]) if x[0] in PHASE_ORDER else len(PHASE_ORDER)
    )
    
    chart_data = []
    for phase, data in sorted_phases:
        chart_data.append({
            "phase": phase,
            "trial_count": data["count"],
            "citations": data["citations"]
        })
    
    
    viz_specification = { #now we construct json & return it
        "visualization": {
            "type": "bar_chart",
            "title": f"Distribution of Clinical Trials for {search_term.capitalize()}",
            "encoding": {"x": {"field": "phase", "type": "nominal"}, "y": {"field": "trial_count", "type": "quantitative"}},
            "data": chart_data,
            "meta": {"user_prompt": user_query, "resolved_keyword": search_term, "data_source": "ClinicalTrials.gov API V2"}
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