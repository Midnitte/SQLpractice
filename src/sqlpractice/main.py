from faker import Faker
from collections import OrderedDict
import duckdb

fake = Faker()
Faker.seed(42)

num_rows = 5000
equipment = [fake.unique.bothify(text='EQ-#####') for _ in range(5)]
weights = [0.05, 0.25, 0.15, 0.30, 0.25]
equipment_ids = OrderedDict(zip(equipment, weights))
data = [
    {
        'equipment_id': fake.random_element(elements=equipment_ids),
        'date': fake.date_between(start_date="-2y", end_date="today"),
        'test_result': fake.boolean(chance_of_getting_true=80),
     }
    for i in range(num_rows)
]

duckdb.execute(
    "CREATE TABLE IF NOT EXISTS results AS SELECT r.* FROM (SELECT unnest($data) AS r)",
    {"data": data}
)


# 5 most recent failures
query = """
SELECT *
FROM results AS r
WHERE r.test_result IS false
ORDER BY r.date DESC
LIMIT 5
"""
duckdb.sql(query).show()

# What was the pass rate over the past year for each equipment?
query = """
SELECT
    equipment_id,
    ROUND(AVG(test_result::INT) * 100, 2) AS test_percent
FROM results AS r
WHERE r.date BETWEEN '2026-01-01' AND '2026-12-31'
GROUP BY r.equipment_id
"""
duckdb.sql(query).show()


