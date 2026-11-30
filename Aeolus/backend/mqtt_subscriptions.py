import json
from mqtt_client import fast_mqtt
from loguru import logger
import serial_reader

# Define topic constants in one place to avoid typos
HIGH_PRESSURE_TOPIC = "aeolus/pressure/high"

@fast_mqtt.subscribe(HIGH_PRESSURE_TOPIC)
async def high_pressure_callback(client, topic: str, payload: bytes, qos: int, properties) -> None:
    """Callback triggered when a message is published to the high pressure topic."""
    try:
        raw_string = payload.decode("utf-8")
        data = json.loads(raw_string)
        pressure = data.get("pressure")

        if pressure is None:    
            logger.warning(f"Payload on '{topic}' missing 'pressure' key: {data}")
            return
        logger.info(f"[SUBSCRIBER | {topic}] Pressure received: {pressure}")

    except (UnicodeDecodeError, json.JSONDecodeError) as err:
        logger.error(f"Failed to decode JSON payload on '{topic}': {err}")

@fast_mqtt.subscribe("aeolus/stream")
async def stream_callback(client, topic, payload, qos, properties):
    try:
        raw_string = payload.decode("utf-8")
        data = json.loads(raw_string)
        state = data.get("state") # integer
        serial_reader.ser.write(bytes([state]) + b"\n") # need delimeter so stm knows where message ends
        # if (state == 1):
        #     logger.success("started streaming")
        # elif (state == 0):
        #     logger.success("stopped streaming")
    except (UnicodeDecodeError, json.JSONDecodeError) as err:
        logger.error(f"Failed to decode JSON payload on '{topic}': {err}")