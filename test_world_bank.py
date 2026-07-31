from pipelines.world_bank import get_latest_indicator

data = get_latest_indicator(
    country_code="CAN",
    indicator_code="NY.GDP.MKTP.KD.ZG"
)

print(data)