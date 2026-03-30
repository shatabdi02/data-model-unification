import json
import unittest
from datetime import datetime, timezone


# ---------- Helpers ----------

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def iso_to_millis(iso_str):
    dt = datetime.strptime(iso_str, '%Y-%m-%dT%H:%M:%S.%fZ')
    dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def parse_location(location_str):
    parts = location_str.split('/')
    if len(parts) != 5:
        raise ValueError("Invalid location format")

    return {
        'country': parts[0],
        'city': parts[1],
        'area': parts[2],
        'factory': parts[3],
        'section': parts[4]
    }


def build_result(deviceID, deviceType, timestamp, location, status, temperature):
    return {
        'deviceID': deviceID,
        'deviceType': deviceType,
        'timestamp': timestamp,
        'location': location,
        'data': {
            'status': status,
            'temperature': temperature
        }
    }


# ---------- Converters ----------

def convertFromFormat1(jsonObject):
    location = parse_location(jsonObject['location'])

    return build_result(
        deviceID=jsonObject['deviceID'],
        deviceType=jsonObject['deviceType'],
        timestamp=jsonObject['timestamp'],
        location=location,
        status=jsonObject['operationStatus'],
        temperature=jsonObject['temp']
    )


def convertFromFormat2(jsonObject):
    timestamp = iso_to_millis(jsonObject['timestamp'])

    location = {
        'country': jsonObject['country'],
        'city': jsonObject['city'],
        'area': jsonObject['area'],
        'factory': jsonObject['factory'],
        'section': jsonObject['section']
    }

    return build_result(
        deviceID=jsonObject['device']['id'],
        deviceType=jsonObject['device']['type'],
        timestamp=timestamp,
        location=location,
        status=jsonObject['data']['status'],
        temperature=jsonObject['data']['temperature']
    )


def main(jsonObject):
    if 'device' in jsonObject:
        return convertFromFormat2(jsonObject)
    return convertFromFormat1(jsonObject)


# ---------- Tests ----------

jsonData1 = load_json("./data-1.json")
jsonData2 = load_json("./data-2.json")
jsonExpectedResult = load_json("./data-result.json")


class TestSolution(unittest.TestCase):

    def test_dataType1(self):
        self.assertEqual(main(jsonData1), jsonExpectedResult)

    def test_dataType2(self):
        self.assertEqual(main(jsonData2), jsonExpectedResult)


if __name__ == '__main__':
    unittest.main()