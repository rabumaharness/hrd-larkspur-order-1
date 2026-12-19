def file_packing_report(view):
    history = view.history
    period = view.period
    now = view.now
    entity_money = {}
    for row in history:
        entity = row.get('entity', 'unknown')
        money = row.get('money', {})
        for amount in money.values():
            entity_money[entity] = entity_money.get(entity, 0) + amount
    entity_A = entity_money.get('A', 0)
    entity_B = entity_money.get('B', 0)
    body = view.render('packing_report_summary',
        entity_A=view.money(entity_A),
        entity_B=view.money(entity_B),
        period=period
    )
    summary = f"Weekly packing report for {period}"
    return {
        'effects': [{'effect': 'file_report', 'args': {'body': body}}],
        'summary': summary
    }
