CREATE TABLE IF NOT EXISTS datapoints (
    id SERIAL PRIMARY KEY,
    type VARCHAR(50) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    metadata JSONB
);

CREATE INDEX IF NOT EXISTS idx_datapoints_type ON datapoints(type);
CREATE INDEX IF NOT EXISTS idx_datapoints_timestamp ON datapoints(timestamp DESC);

INSERT INTO datapoints (type, latitude, longitude, timestamp, metadata)
VALUES
    ('flight', 25.276987, 55.296249, '2026-01-01 10:00:00', '{"flight_number": "EK1", "altitude": 35000}'),
    ('ship', 25.204800, 55.270800, '2026-01-01 10:05:00', '{"mmsi": "123456789", "speed_knots": 14.2}'),
    ('satellite', 25.300000, 55.300000, '2026-01-01 10:10:00', '{"norad_id": "25544", "name": "ISS"}')
ON CONFLICT (id) DO NOTHING;
