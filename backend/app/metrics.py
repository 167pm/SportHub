def competence(values):
    """Pairs of (score 1..5, positive weight)."""
    if not values or any(not 1 <= v <= 5 or w <= 0 for v,w in values):
        raise ValueError('Invalid scores or weights')
    return round(100 * sum(v*w for v,w in values) / (5*sum(w for _,w in values)), 2)

def service_metrics(rows):
    if not rows: return {'csat': None, 'nps': None, 'average': None, 'count': 0}
    n = len(rows)
    return {'csat': round(100*sum(r >= 4 for r,_ in rows)/n,2),
            'nps': round(100*(sum(nps >= 9 for _,nps in rows)-sum(nps <= 6 for _,nps in rows))/n,2),
            'average': round(sum(r for r,_ in rows)/n,2), 'count': n}
