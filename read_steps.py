import json
with open(r'C:\Users\Sarayu\.gemini\antigravity\brain\ffa6afbc-a0e9-43e0-9ec1-ac3268187738\.system_generated\logs\transcript.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        data = json.loads(line)
        idx = data.get('step_index', 0)
        if idx >= 1500:
            tc = data.get('tool_calls')
            if tc:
                for call in tc:
                    name = call.get('name')
                    args = call.get('args', {})
                    if name in ['edit_file', 'write_file']:
                        print(f"STEP {idx}: {name} -> {args.get('Path')}")
                    elif name == 'invoke_subagent':
                        print(f"STEP {idx}: invoke_subagent -> {args.get('Role')} | {args.get('Prompt')[:60]}")
                    elif name == 'run_command':
                        print(f"STEP {idx}: run_command -> {args.get('toolSummary')}")
