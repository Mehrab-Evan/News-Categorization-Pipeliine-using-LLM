import time
import ast
import psycopg
import pandas as pd
from AI_Transform import transform

conn = psycopg.connect(
    host="localhost",
    dbname="news_hunter_wh",
    user="mehrabevan",
    password="mehrabevan",
    port=5432
)

query = """
SELECT
    title,
    link,
    content,
    created_at
FROM public.raw_scraped_news
ORDER BY created_at DESC
"""

df = pd.read_sql(query, conn)

print(df.head())
print(df.shape)

for row in df.itertuples(index=False):
    time.sleep(3)
    LLM_response = transform(row.content)
    response_dict = ast.literal_eval(LLM_response)

    # Extract values into variables
    category = response_dict["Category"]
    region = response_dict["Region"]
    accident = response_dict["Accident"]
    death = response_dict["Death"]
    crime = response_dict["Crime"]

    # Print to check
    print(category, region, accident, death, crime)
    # print(LLM_response)
    print(row.title, row.link, row.content, row.created_at)

    insert_query = """
        INSERT INTO public.transformed_news
        (title, link, content, created_at, category, region, accident, death, crime)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
    cur = conn.cursor()

    cur.execute(
        insert_query,
        (row.title, row.link, row.content, row.created_at, category, region, accident, death, crime)
    )

conn.commit()
conn.close()

