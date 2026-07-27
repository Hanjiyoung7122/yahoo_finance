import dotenv
import pymysql
import yfinance as yf
import os

# .env 파일 읽어서 메모리 로드
dotenv.load_dotenv()
# 메모리 .env파일에서 변수 읽기
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
print(f"DB_USER : {DB_USER}")
print(f"DB_PASSWORD : {DB_PASSWORD}")

conn = pymysql.connect(
    host="localhost",
    user=DB_USER,
    password=DB_PASSWORD,
    database="yahoo_stock",
    charset="utf8"
)
cursor = conn.cursor()

sql = """
SELECT
    sp.trade_date,
    sp.ticker,
    c.company_name,
    sp.open_price,
    sp.high_price,
    sp.low_price,
    sp.close_price,
    sp.volume
FROM stock_price sp
INNER JOIN company c
    ON sp.ticker = c.ticker
ORDER BY sp.trade_date DESC, sp.ticker
LIMIT 50
"""
cursor.execute(sql)

tickers = [
    "AAPL",
    "MSFT",
    "GOOGL",
    "AMZN",
    "META",
    "NVDA",
    "TSLA",
    "NFLX",
    "AMD",
    "INTC"
]

rows = cursor.fetchall()

print(f"{'Date':<12}{'Ticker':<8}{'Company':<15}{'Open':>10}{'High':>10}")

for row in rows:
    print(f"{str(row[0]):<12}{row[1]:<8}{row[2]:<15}{row[3]:>10}{row[4]:>10}")



for ticker in tickers:
    print(f"{ticker} 수집중...")

    df = yf.download(
        ticker,
        period="1y",
        auto_adjust=True,
        progress=True,
        multi_level_index=False
    )
    print(df.head(10))    

    for date, row in df.iterrows():

        sql = """
        INSERT IGNORE INTO stock_price
        (
            ticker,
            trade_date,
            open_price,
            high_price,
            low_price,
            close_price,
            volume
        )
        VALUES
        (
            %s,%s,%s,%s,%s,%s,%s
        )
        """

        cursor.execute(sql, (
            ticker,
            date.strftime("%Y-%m-%d"),
            float(row["Open"]),
            float(row["High"]),
            float(row["Low"]),
            float(row["Close"]),
            int(row["Volume"])
        ))

    conn.commit()
    print(f"{ticker} 저장 완료")

cursor.close()
conn.close()   