import math

def round_robin(request, states):
    # Deterministic request ID ends in a decimal index.
    return int(request['id'].split('_')[-1]) % len(states)

def least_backlog(request, states):
    return min(range(len(states)), key=lambda i:(states[i]['queued_work_ms'], i))

def student_router(request, states):
    """Score replicas by projected TTFT and burst-adapted home affinity."""
    def predicted_ttft(i):
        # Estimate wait plus prefill, using a projected cache hit when available.
        state = states[i]
        hit = request['prefix'] in state['projected_prefixes']
        prompt = request['prompt_tokens'] - (request['prefix_tokens'] if hit else 0)
        return state['queued_work_ms'] + 10 + math.ceil(prompt / 64) * 12

    def home_affinity(i, home_bonus):
        # Sticky affinity applies to the home replica on hits and misses alike.
        home = sum(ord(char) for char in request['prefix']) % len(states)
        return home_bonus if i == home else 0

    def burst_ramp(q_min):
        # Turn affinity on above q0, then ramp it up to b0 over t_burst.
        ramp = min(1.0, max(0.0, (q_min - q0) / t_burst))
        return b0 * ramp

    use_pred_ttft=True
    use_home=True
    use_burst_ramp=True
    b0=100.0
    q0=50.0
    t_burst=100.0
    
    # Summarize cluster load and calculate the optional home bonus.
    q_min = min(state['queued_work_ms'] for state in states)
    home_bonus = 0.0
    if use_home:
        home_bonus = burst_ramp(q_min) if use_burst_ramp and t_burst > 0 else b0

    # Pick the lowest score; ties go to the shorter queue and lower index.
    scores = []
    for i, state in enumerate(states):
        score = predicted_ttft(i) if use_pred_ttft else state['queued_work_ms']
        if use_home:
            score -= home_affinity(i, home_bonus)
        scores.append((score, state['queued_work_ms'], i))
    return min(range(len(states)), key=scores.__getitem__)
