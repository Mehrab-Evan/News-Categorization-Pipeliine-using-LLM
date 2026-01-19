import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

from Scrape_KalerKantho_Nested_News_Detailed_Step02 import Scrape_Internal_Data

from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType
from pyspark.sql.functions import current_timestamp

# ---- Spark session ----
spark = SparkSession.builder \
    .appName("KalerKanthoScraper") \
    .config(
        "spark.jars",
        "/Users/mehrabevan/Desktop/MeMac/Personal Learning Project/NewsHunter/postgresql-42.7.4.jar"
    )\
    .getOrCreate()

data = []

def upload_spark_df_to_postgres(df):
    jdbc_url = "jdbc:postgresql://localhost:5432/news_hunter_wh"
    (
        df.write
        .format("jdbc")
        .option("url", jdbc_url)
        .option("dbtable", "public.raw_scraped_news")
        .option("user", "mehrabevan")
        .option("password", "mehrabevan")
        .option("driver", "org.postgresql.Driver")
        .option("batchsize", 10000)
        .mode("overwrite")   # or overwrite
        .save()
    )

def full_data_set(title, link, raw_bangla_text):
    data.append({
        "title": title,
        "link": link,
        "content": raw_bangla_text
    })

def spark_df_create():
    schema = StructType([
        StructField("title", StringType(), True),
        StructField("link", StringType(), True),
        StructField("content", StringType(), True)
    ])

    df = spark.createDataFrame(data, schema=schema)
    # Add current date and time column
    df = df.withColumn("created_at", current_timestamp())
    df.show(truncate=False)
    upload_spark_df_to_postgres(df)

BASE_URL = "https://www.kalerkantho.com"

# ---- Selenium setup ----
chrome_options = Options()
chrome_options.add_argument("--headless=new")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--window-size=1400,900")
chrome_options.add_argument(
    "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/142.0.0.0 Safari/537.36"
)

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=chrome_options
)

try:
    driver.get(BASE_URL)
    time.sleep(5)  # allow JS + anti-bot to settle

    soup = BeautifulSoup(driver.page_source, "html.parser")
    news_blocks = soup.find_all("div", class_="row position-relative")

    for block in news_blocks:
        title_tag = block.find("h5")
        if not title_tag:
            continue

        title = title_tag.get_text(strip=True)

        link_tag = block.find("a", class_="stretched-link")
        if not link_tag or not link_tag.get("href"):
            continue

        href = link_tag.get("href").lstrip("/")
        link = f"{BASE_URL}/{href}"

        time.sleep(2)  # anti-ban delay
        raw_bangla_text = Scrape_Internal_Data(link)

        print("Title:", title)
        print("Link:", link)
        print("Description:", raw_bangla_text)
        print("-" * 80)
        full_data_set(title, link, raw_bangla_text)
finally:
    driver.quit()

spark_df_create()
