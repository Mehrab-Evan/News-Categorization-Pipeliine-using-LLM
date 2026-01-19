import pandas as pd
import psycopg
import matplotlib.pyplot as plt
import seaborn as sns

# 1️⃣ Connect to PostgreSQL
conn = psycopg.connect(
    host="localhost",
    dbname="news_hunter_wh",
    user="mehrabevan",
    password="mehrabevan",
    port=5432
)

# 2️⃣ Read the table into a DataFrame
query = "SELECT category, COUNT(*) as count FROM public.transformed_news GROUP BY category ORDER BY count DESC;"
df = pd.read_sql(query, conn)

# Close the connection
conn.close()

# 3️⃣ Visualize using Matplotlib
# plt.figure(figsize=(8,5))
# plt.bar(df['category'], df['count'], color='skyblue')
# plt.xlabel('Category')
# plt.ylabel('Number of News')
# plt.title('Number of News per Category')
# plt.xticks(rotation=45)
# plt.show()

# OR 4️⃣ Visualize using Seaborn (better style)
plt.figure(figsize=(8,5))
sns.barplot(data=df, x='category', y='count', palette='viridis')
plt.title('Number of News per Category')
plt.xticks(rotation=45)
plt.show()


# git remote add origin https://github.com/Mehrab-Evan/News-Categorization-Pipeliine-using-LLM.git
# git branch -M master
# git push -u origin master