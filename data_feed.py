
    global _CANDLE_CACHE, _CACHE_LAST_SLOT

    minutes = TIMEFRAME_MINUTES.get(timeframe)

    if minutes is None:
        timeframe = "5m"
        minutes = 5

    now_slot = int(time.time() // 60)

    required = count * minutes + minutes + 5

    # Initialize historical demo candles
    if not _CANDLE_CACHE or len(_CANDLE_CACHE) < required:
        _CANDLE_CACHE = []
        _CACHE_LAST_SLOT = None

        start_slot = now_slot - required + 1
        price = 25000.0

        for slot in range(start_slot, now_slot + 1):
            candle = generate_one_candle(slot, price)
            _CANDLE_CACHE.append(candle)
            price = candle["close"]

        _CACHE_LAST_SLOT = now_slot

    # Add only newly completed minutes
    while _CACHE_LAST_SLOT < now_slot:
        last_price = _CANDLE_CACHE[-1]["close"]
        next_slot = _CACHE_LAST_SLOT + 1

        candle = generate_one_candle(next_slot, last_price)
        _CANDLE_CACHE.append(candle)

        _CACHE_LAST_SLOT = next_slot
