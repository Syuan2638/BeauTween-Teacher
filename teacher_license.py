from datetime import datetime, timezone, timedelta
TZ = timezone(timedelta(hours=8))
END = datetime(2027, 1, 7, tzinfo=TZ)
def allowed(now=None):
    return (now if now is not None else datetime.now(TZ)) < END
